import json
import pika
import pytest
from rest_framework.test import APIClient
from src.config import DEFAULT_PAGINATION_SIZE
from src.core.video.infra.video_converted_rabbitmq_consumer import VideoConvertedRabbitMQConsumer
from src.django_project.video_app.repository import DjangoORMVideoRepository


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.mark.django_db
class TestUploadVideo:
    def test_user_can_upload_a_video(self, api_client: APIClient) -> None:
        # Cria uma categoria
        create_category_response = api_client.post(
            "/api/categories/",
            {
                "name": "Movie",
                "description": "Movie description",
            },
        )
        assert create_category_response.status_code == 201
        created_category_id = create_category_response.data["id"]

        # Cria um gênero
        create_genre_response = api_client.post(
            "/api/genres/",
            {
                "name": "Action",
                "description": "Action description",
            },
        )
        assert create_genre_response.status_code == 201
        created_genre_id = create_genre_response.data["id"]

        # Cria um cast member
        create_cast_member_response = api_client.post(
            "/api/cast_members/",
            {
                "id": "a8451db1-f073-42ba-ad4a-3dab56f6dcc6",
                "type": "DIRECTOR",
                "name": "John Doe",
            },
        )
        assert create_cast_member_response.status_code == 201
        created_cast_member_id = create_cast_member_response.data["id"]

        # Cria um vídeo
        create_video_response = api_client.post(
            "/api/videos/",
            {
                "title": "Test Video",
                "description": "Test video description",
                "launch_year": 2024,
                "duration": 120,
                "opened": False,
                "rating": "L",
                "categories": [created_category_id],
                "genres": [created_genre_id],
                "cast_members": [created_cast_member_id],
            },
        )
        print(f"Create video response: {create_video_response.data}")
        assert create_video_response.status_code == 201
        created_video_id = create_video_response.data["id"]

        # Faz o upload do vídeo
        with open("test.mp4", "rb") as video_file:
            upload_video_response = api_client.patch(
                f"/api/videos/{created_video_id}/",
                {"video_file": video_file},
                format="multipart",
            )
            print(f"Upload video response: {upload_video_response.data}")
            assert upload_video_response.status_code == 200

        QUEUE = "videos.converted"
        HOST = "localhost"
        PORT = 5672

        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=HOST,
                port=PORT,
            ),
        )
        channel = connection.channel()
        channel.queue_declare(queue=QUEUE)

        message = {
            "error": "",
            "video": {
                "resource_id": f"{created_video_id}.VIDEO",
                "encoded_video_folder": "/path/to/encoded/video",
            },
            "status": "COMPLETED",
        }
        body = json.dumps(message).encode()
        channel.basic_publish(exchange='', routing_key=QUEUE, body=body)
        print("Sent message")
        connection.close()

        # Processa a mensagem diretamente (sem depender de um consumer externo)
        consumer = VideoConvertedRabbitMQConsumer()
        consumer.on_message(body)

        video = DjangoORMVideoRepository().get_by_id(created_video_id)
        assert video is not None
        assert video.video is not None
        assert video.video.status == "COMPLETED"
