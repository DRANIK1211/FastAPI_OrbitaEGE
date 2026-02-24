from app.services.gigachat import GigachatService

_gigachat_service = None


def get_gigachat_service():
    global _gigachat_service
    if _gigachat_service is None:
        _gigachat_service = GigachatService()
    return _gigachat_service
