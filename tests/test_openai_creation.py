import base64
from io import BytesIO
import json
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from video_studio.content import example
from video_studio.openai_creation import CreationError, OpenAICreation


def package_bytes():
    contract = example()
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr("AIDT_Video.json", json.dumps(contract))
        for name in {block["image"] for block in contract["blocks"]}:
            archive.writestr(name, b"\x89PNG\r\n\x1a\nexample")
    return stream.getvalue()


class OpenAICreationTests(unittest.TestCase):
    def test_missing_key_never_calls_api(self):
        with patch.dict("os.environ", {}, clear=True), patch("video_studio.openai_creation.urlopen") as network:
            with self.assertRaises(CreationError):
                OpenAICreation().turn("prompt")
            network.assert_not_called()

    def test_invalid_key_is_rejected_without_exposing_it(self):
        with self.assertRaises(CreationError) as error:
            OpenAICreation("secret\ninvalid")
        self.assertNotIn("secret", str(error.exception))

    def test_conversation_and_validated_archive(self):
        client = OpenAICreation("test-key", "test-model")
        archive = package_bytes()
        responses = [
            {"id": "r1", "output": [{"type": "message", "content": [
                {"type": "output_text", "text": "¿Qué duración?"}]}]},
            {"id": "r2", "output": [{"type": "image_generation_call",
                                   "result": base64.b64encode(b"image").decode()}]},
            {"id": "r3", "output": [{"type": "message", "content": [
                {"type": "output_text", "text": "ZIP", "annotations": [
                    {"type": "container_file_citation", "container_id": "c1",
                     "file_id": "f1", "filename": "video.zip"}]}]}]},
            archive,
        ]
        responses.insert(2, {"id": "c1"})
        with patch.object(client, "request", side_effect=responses) as request, \
                patch.object(client, "upload", return_value="/mnt/data/image.png"):
            self.assertIn("duración", client.turn("prompt")[0])
            client.turn("30 segundos")
            _, result = client.turn("Empaqueta", package=True)
        self.assertEqual(result, archive)
        self.assertEqual(request.call_args_list[1].args[1]["previous_response_id"], "r1")
        self.assertEqual(request.call_args_list[3].args[1]["previous_response_id"], "r2")

    def test_invalid_archive_is_rejected(self):
        client = OpenAICreation("test-key")
        response = {"id": "r1", "output": [{"type": "message", "content": [
            {"type": "output_text", "annotations": [{"type": "container_file_citation",
              "container_id": "c1", "file_id": "f1", "filename": "bad.zip"}]}]}]}
        with patch.object(client, "request", side_effect=[{"id": "c1"}, response, b"invalid"]):
            with self.assertRaises(ValueError):
                client.turn("package", package=True)

    def test_corporate_routes_and_authentication(self):
        client = OpenAICreation("corporate-secret", "deployment",
                                 base_url="https://gateway.example/openai/v1/",
                                 responses_path="/deploy/responses?api-version=1",
                                 containers_path="/tools/containers",
                                 auth_header="api-key", bearer=False)
        with patch.object(client, "request", return_value={"id": "r1"}) as request:
            client.turn("hola")
        self.assertEqual(request.call_args.args[0], "/deploy/responses?api-version=1")
        self.assertEqual(client.base_url, "https://gateway.example/openai/v1")
        self.assertEqual(client.headers(), {"api-key": "corporate-secret"})
        with patch.object(client, "request", side_effect=[{"id": "c1"}, {"id": "r2"}]) as request:
            client.turn("zip", package=True)
        self.assertEqual(request.call_args_list[0].args[0], "/tools/containers")

    def test_invalid_corporate_urls_and_routes(self):
        for options in ({"base_url": "http://gateway.example"},
                        {"base_url": "https://user:secret@gateway.example"},
                        {"responses_path": "//other.example/responses"},
                        {"containers_path": "/../files"},
                        {"auth_header": "Host"}):
            with self.subTest(options=options), self.assertRaises(CreationError):
                OpenAICreation("secret", **options)

    def test_text_chat_sends_history_without_tools(self):
        client = OpenAICreation("secret", "deployment", base_url="https://gateway.example/v1")
        response = {"status": "completed", "output": [
            {"type": "message", "content": [{"type": "output_text", "text": "Hola"}]}]}
        with patch.object(client, "request", return_value=response) as request:
            answer = client.text_turn("Instrucciones", [("user", "Hola")])
        self.assertEqual(answer, "Hola")
        path, payload = request.call_args.args
        self.assertEqual(path, "/responses")
        self.assertEqual(payload["model"], "deployment")
        self.assertEqual(payload["input"], [{"role": "user", "content": "Hola"}])
        self.assertNotIn("tools", payload)
        self.assertFalse(payload["store"])

    def test_text_chat_reports_empty_response(self):
        client = OpenAICreation("secret")
        with patch.object(client, "request", return_value={"output": []}):
            with self.assertRaises(CreationError):
                client.text_turn("", [("user", "Hola")])

    def test_saved_model_list_and_legacy_migration(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from video_studio import app_settings

        with TemporaryDirectory() as directory:
            app_settings.initialize(directory)
            config = app_settings.ai_connection(directory)
            config.update(base_url="https://gateway.example/v1", key="secret", model="luna", models=[])
            legacy = {key: value for key, value in config.items() if key != "models"}
            app_settings.write("ai-connection.json", legacy, directory)
            self.assertEqual(app_settings.ai_connection(directory)["models"], ["luna"])
            config["models"] = ["luna", "terra", "sol", "luna"]
            app_settings.save_ai_connection(config, directory)
            saved = app_settings.ai_connection(directory)
            self.assertEqual(saved["models"], ["luna", "terra", "sol"])
            self.assertTrue((Path(directory) / "ai-connection.json").is_file())
