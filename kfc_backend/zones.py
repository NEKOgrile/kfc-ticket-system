# zones.py

def build_kfc_location_code(restaurant: str, raw_code: str) -> str:
    """
    Permet d'adapter le code selon la zone / ville
    Ex: Albi → 33K + code
    """
    name = restaurant.lower()

    if "albi" in name:
        return f"33K{raw_code}"

    # fallback par défaut
    return raw_code
