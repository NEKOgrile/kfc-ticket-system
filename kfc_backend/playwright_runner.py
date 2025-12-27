# playwright_runner.py
from kfc_listens_auto import run_kfc_survey


def launch_playwright(data):
    day = data.date.split("/")[0]
    hour, minute = data.time.split(":")

    return run_kfc_survey(
        restaurant=data.restaurant,
        restaurant_code=data.restaurant_code,
        check_number=data.check,
        day=day,
        hour=hour,
        minute=minute,
        email=data.email,
    )
