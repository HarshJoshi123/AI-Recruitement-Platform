from arq.connections import RedisSettings
from app.services.process_application import process_application as process_application_service


async def process_application(ctx, application_id: int):
    await process_application_service(application_id)


class WorkerSettings:
    functions = [process_application]
    redis_settings = RedisSettings(host="localhost", port=6379)
