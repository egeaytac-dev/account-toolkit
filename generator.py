# Gmail dot variant generator - creates all possible dot combinations
import hashlib

def parse_email(email):
    """
    Parse the email into local and domain parts.
    Raises ValueError if invalid.
    """
    if '@' not in email or email.count('@') != 1:
        raise ValueError("Geçersiz email formatı")
    local, domain = email.split('@', 1)
    if not local or not domain:
        raise ValueError("Geçersiz email formatı")
    return local, domain

def normalize_local(local):
    """
    Remove all dots from the local part.
    """
    return local.replace('.', '')

def is_gmail_domain(domain):
    """
    Check if the domain is Gmail-related.
    """
    return domain.lower() in ['gmail.com', 'googlemail.com']

def generate_variants(normalized_local, domain):
    """
    Generate all possible dotted variants.
    """
    n = len(normalized_local)
    if n < 2:
        return [normalized_local + '@' + domain]
    
    variants = []
    for mask in range(1 << (n - 1)):
        variant = normalized_local[0]
        for i in range(1, n):
            if mask & (1 << (i - 1)):
                variant += '.'
            variant += normalized_local[i]
        variants.append(variant + '@' + domain)
    return variants