import pytest

from bot.services.worlds_storage_service import WordsStorageService


@pytest.fixture(scope="module")
def words_service():
    return WordsStorageService()

def test_get_words(words_service):
    words_dict = words_service.get_words()
    assert words_dict is not None


def test_save_words_dict(words_service):
    test_data = {
        "hello": ["привет", "здравствуйте"],
        "world": ["мир", "земля"]
    }
    words_service.save_words_dict(test_data)
    retrieved_data = words_service.get_words()
    assert set(retrieved_data.keys()) & {"hello", "world"} == {"hello", "world"}