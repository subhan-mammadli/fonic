from src.search import locate, concatenate, extract
import pytest


def test_locate():
    assert locate("samples/scourgify.py", "main") == (6, 20)
    # Type variable name
    with pytest.raises(ValueError):
        assert locate("samples/scourgify.py", "house")
    # Type absent function
    with pytest.raises(ValueError):
        assert locate("samples/scourgify.py", "check_functions")
    # Type absent file
    with pytest.raises(FileNotFoundError):
        assert locate("samples/something.py", "main")


def test_concatenate():
    assert concatenate(["a", "b", "c"]) == "abc"
    assert concatenate(["hello\n", "world\n"]) == "hello\nworld\n"
    assert concatenate([]) == ""
    assert concatenate(["x"]) == "x"
    assert concatenate(["", "a"]) == "a"


def test_extract():
    extracted = [
        '"Abbott, Hannah",Hufflepuff\n',
        '"Bell, Katie",Gryffindor\n',
        '"Bones, Susan",Hufflepuff\n',
        '"Boot, Terry",Ravenclaw\n',
        '"Brown, Lavender",Gryffindor\n',
        '"Bulstrode, Millicent",Slytherin\n',
        '"Chang, Cho",Ravenclaw\n',
        '"Clearwater, Penelope",Ravenclaw\n',
    ]
    with open("samples/before.csv", "r") as sample:
        file = sample.read()
    assert extract(file, 2, 9) == extracted
    assert extract("a\nb\nc\n", 1, 2) == ["a\n", "b\n"]
    assert extract(file, 2, 2) == ['"Abbott, Hannah",Hufflepuff\n']
    assert extract("", 1, 1) == []
