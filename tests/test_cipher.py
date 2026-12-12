"""
Unit Tests for Caesar Cipher Algorithm
"""

import pytest
from cipher import encrypt, decrypt, bruteforce, get_alphabet_mapping, validate_input


def test_standard_encryption_example():
    # Example from spec: HELLO WORLD, key=3 -> KHOOR ZRUOG
    assert encrypt("HELLO WORLD", 3) == "KHOOR ZRUOG"


def test_standard_decryption_example():
    # Example from spec: KHOOR ZRUOG, key=3 -> HELLO WORLD
    assert decrypt("KHOOR ZRUOG", 3) == "HELLO WORLD"


def test_alphabet_wrapping():
    # X, Y, Z wrap to A, B, C with key=3
    assert encrypt("XYZ", 3) == "ABC"
    assert decrypt("ABC", 3) == "XYZ"
    
    # Lowercase wrap
    assert encrypt("xyz", 3) == "abc"
    assert decrypt("abc", 3) == "xyz"


def test_preserve_case():
    plaintext = "Caesar Cipher Python 3.14"
    ciphertext = encrypt(plaintext, 5)
    decrypted = decrypt(ciphertext, 5)
    assert decrypted == plaintext
    # Verify cases in shifted text
    assert ciphertext[0] == 'H'  # C -> H
    assert ciphertext[1] == 'f'  # a -> f


def test_preserve_special_characters_numbers():
    text = "Secret-Code #42: user@example.com [2026]!"
    key = 13
    ciphertext = encrypt(text, key)
    assert decrypt(ciphertext, key) == text
    # Digits and symbols unchanged
    assert "#42" in ciphertext
    assert "@" in ciphertext
    assert "[2026]!" in ciphertext


def test_boundary_keys():
    # Key 1
    assert encrypt("ABC", 1) == "BCD"
    assert decrypt("BCD", 1) == "ABC"
    
    # Key 25
    assert encrypt("A", 25) == "Z"
    assert decrypt("Z", 25) == "A"


def test_invalid_keys():
    with pytest.raises(ValueError):
        encrypt("Hello", 0)
        
    with pytest.raises(ValueError):
        encrypt("Hello", 26)
        
    with pytest.raises(ValueError):
        encrypt("Hello", -5)
        
    with pytest.raises(ValueError):
        encrypt("Hello", "three")  # type: ignore


def test_empty_or_whitespace_message():
    with pytest.raises(ValueError):
        encrypt("", 3)
        
    with pytest.raises(ValueError):
        encrypt("   \t\n  ", 3)


def test_max_length_limit():
    long_msg = "A" * 501
    with pytest.raises(ValueError) as exc:
        encrypt(long_msg, 3)
    assert "exceeds maximum allowed length" in str(exc.value)
    
    # 500 chars should pass
    valid_long = "A" * 500
    assert len(encrypt(valid_long, 3)) == 500


def test_bruteforce():
    ciphertext = encrypt("CYBERSECURITY", 7)
    candidates = bruteforce(ciphertext, known_plaintext="CYBERSECURITY")
    
    assert len(candidates) == 25
    match = [c for c in candidates if c["is_match"]]
    assert len(match) == 1
    assert match[0]["key"] == 7
    assert match[0]["decrypted_text"] == "CYBERSECURITY"


def test_alphabet_mapping():
    mapping = get_alphabet_mapping(3)
    assert mapping["shift"] == 3
    assert mapping["uppercase_shifted"].startswith("DEF")
    assert mapping["uppercase_shifted"].endswith("ABC")
