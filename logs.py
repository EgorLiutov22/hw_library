import logging
import functools

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def log_operation(func):

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.info(f"Выполнение операции: {func.__name__}")
        try:
            result = func(*args, **kwargs)
            logger.info(f"Операция {func.__name__} выполнена успешно")
            return result
        except Exception as e:
            logger.error(f"Ошибка в операции {func.__name__}: {str(e)}")
            raise

    return wrapper
