"""
Caesar Cipher Algorithm Implementation
Academic Cybersecurity Project Module
"""

import string

UPPERCASE = string.ascii_uppercase
LOWERCASE = string.ascii_lowercase
MAX_MESSAGE_LENGTH = 500
MIN_KEY = 1
MAX_KEY = 25


def validate_input(text: str, shift: int) -> tuple[bool, str]:
    """
    Validate input parameters for Caesar cipher operations.
    Returns (is_valid, error_message).
    """
    if text is None or not isinstance(text, str):
        return False, "Message must be a valid text string."
    
    clean_text = text.strip()
    if not clean_text:
        return False, "Message cannot be empty or contain only whitespace."
    
    if len(text) > MAX_MESSAGE_LENGTH:
        return False, f"Message exceeds maximum allowed length of {MAX_MESSAGE_LENGTH} characters (current length: {len(text)})."
    
    if not isinstance(shift, int):
        return False, "Shift key must be an integer."
    
    if shift < MIN_KEY or shift > MAX_KEY:
        return False, f"Shift key must be an integer between {MIN_KEY} and {MAX_KEY}."
    
    return True, ""


def encrypt(text: str, shift: int) -> str:
    """
    Encrypt plaintext using Caesar Cipher with specified shift key.
    
    Formula: E(x) = (x + k) mod 26
    
    Preserves:
    - Uppercase and lowercase letters
    - Numbers, punctuation, spaces, and special symbols
    """
    valid, err = validate_input(text, shift)
    if not valid:
        raise ValueError(err)
    
    # Normalize shift within 0-25
    k = shift % 26
    
    result = []
    for char in text:
        if 'A' <= char <= 'Z':
            # Shift uppercase letter: ord('A') is 65
            shifted_char = chr((ord(char) - 65 + k) % 26 + 65)
            result.append(shifted_char)
        elif 'a' <= char <= 'z':
            # Shift lowercase letter: ord('a') is 97
            shifted_char = chr((ord(char) - 97 + k) % 26 + 97)
            result.append(shifted_char)
        else:
            # Non-alphabetic characters remain unchanged
            result.append(char)
            
    return "".join(result)


def decrypt(text: str, shift: int) -> str:
    """
    Decrypt ciphertext using Caesar Cipher with specified shift key.
    
    Formula: D(x) = (x - k) mod 26
    
    Preserves:
    - Uppercase and lowercase letters
    - Numbers, punctuation, spaces, and special symbols
    """
    valid, err = validate_input(text, shift)
    if not valid:
        raise ValueError(err)
    
    # Decryption is encryption with -k (modulo 26)
    k = (-shift) % 26
    
    result = []
    for char in text:
        if 'A' <= char <= 'Z':
            shifted_char = chr((ord(char) - 65 + k) % 26 + 65)
            result.append(shifted_char)
        elif 'a' <= char <= 'z':
            shifted_char = chr((ord(char) - 97 + k) % 26 + 97)
            result.append(shifted_char)
        else:
            result.append(char)
            
    return "".join(result)


def bruteforce(ciphertext: str, known_plaintext: str = None) -> list[dict]:
    """
    Generate all 25 possible decryptions for the given ciphertext.
    
    Educational demonstration of Caesar Cipher vulnerability to exhaustive key search.
    If known_plaintext is provided, marks the candidate that matches (case-insensitive or exact).
    """
    if ciphertext is None or not isinstance(ciphertext, str) or not ciphertext.strip():
        raise ValueError("Ciphertext cannot be empty.")
    
    if len(ciphertext) > MAX_MESSAGE_LENGTH:
        raise ValueError(f"Message exceeds maximum allowed length of {MAX_MESSAGE_LENGTH} characters.")
    
    target = known_plaintext.strip() if known_plaintext and isinstance(known_plaintext, str) else None
    
    results = []
    for key in range(1, 26):
        decrypted_text = decrypt(ciphertext, key)
        is_match = False
        if target:
            is_match = (decrypted_text.strip().lower() == target.lower())
            
        results.append({
            "key": key,
            "decrypted_text": decrypted_text,
            "is_match": is_match
        })
        
    return results


def get_alphabet_mapping(shift: int) -> dict:
    """
    Generate original vs shifted alphabet mapping for visualization.
    """
    if not isinstance(shift, int) or shift < 1 or shift > 25:
        shift = 3
        
    k = shift % 26
    shifted_upper = UPPERCASE[k:] + UPPERCASE[:k]
    shifted_lower = LOWERCASE[k:] + LOWERCASE[:k]
    
    pairs_upper = [{"original": o, "shifted": s} for o, s in zip(UPPERCASE, shifted_upper)]
    pairs_lower = [{"original": o, "shifted": s} for o, s in zip(LOWERCASE, shifted_lower)]
    
    return {
        "shift": shift,
        "uppercase_original": UPPERCASE,
        "uppercase_shifted": shifted_upper,
        "lowercase_original": LOWERCASE,
        "lowercase_shifted": shifted_lower,
        "pairs_upper": pairs_upper,
        "pairs_lower": pairs_lower,
        "direction": f"Each letter is shifted by {shift} position{'s' if shift > 1 else ''} forward."
    }
