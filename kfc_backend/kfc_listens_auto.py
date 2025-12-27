# kfc_listens_auto.py
from playwright.sync_api import sync_playwright
import time
from zones import build_kfc_location_code

URL = "https://customer.kfc-listens.com/jfe/form/SV_88MIR3knTjxpGzs?Q_Language=FR"

HEADLESS = True        # 🔥 PROD = True | DEBUG = False
SLOW_MO = 0 if HEADLESS else 80


def run_kfc_survey(
    restaurant: str,
    restaurant_code: str,
    check_number: str,
    day: str,
    hour: str,
    minute: str,
    email: str,
):
    def log(msg):
        print(msg, flush=True)

    def click_page_suivante(page, wait=1.0):
        btn = page.get_by_role("button", name="Page Suivante")
        btn.wait_for(state="visible", timeout=30000)
        btn.last.scroll_into_view_if_needed()
        btn.last.click(force=True)
        time.sleep(wait)

    def find_frame_with_searchbox(page):
        for _ in range(30):
            for frame in page.frames:
                try:
                    if frame.locator(
                        "input[data-testid='DebouncedInputField__StyledSearchInput']"
                    ).count() > 0:
                        return frame
                except:
                    pass
            time.sleep(0.5)
        return None

    def remplir_date_heure(page):
        page.mouse.wheel(0, 2000)
        time.sleep(0.5)

        page.locator("input[readonly]").first.click(force=True)
        time.sleep(1)

        page.locator(
            f"span.flatpickr-day:not(.prevMonth):not(.nextMonth):has-text('{day}')"
        ).first.click(force=True)

        page.locator("input.flatpickr-hour").fill(hour)
        page.locator("input.flatpickr-minute").fill(minute)
        page.locator("input.flatpickr-minute").press("Enter")
        time.sleep(0.8)

    def answer_radio(page, text):
        page.get_by_text(text, exact=True).click(force=True)
        time.sleep(0.2)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=HEADLESS,
                slow_mo=SLOW_MO
            )
            page = browser.new_page()

            log("➡️ Ouverture KFC Listens")
            page.goto(URL, timeout=60000)
            time.sleep(4)

            click_page_suivante(page)
            click_page_suivante(page)

            frame = find_frame_with_searchbox(page)
            if not frame:
                raise Exception("Frame restaurant introuvable")

            final_code = build_kfc_location_code(restaurant, restaurant_code)
            log(f"🏷️ Code utilisé : {final_code}")

            search = frame.locator(
                "input[data-testid='DebouncedInputField__StyledSearchInput']"
            )
            search.fill(final_code)
            search.press("Enter")
            time.sleep(1)

            frame.locator("input[type='radio']").first.click(force=True)
            click_page_suivante(page)

            page.locator("input.text-input").first.fill(check_number)
            remplir_date_heure(page)
            click_page_suivante(page)

            if page.get_by_text("Commençons l’enquête").count() > 0:
                click_page_suivante(page)

            # Questionnaire (rapide)
            for text in [
                "Borne", "Sur place", "Satisfait", None,
                "Facile", "Satisfait", "Satisfait", "Très satisfait",
                "Ni satisfait ni insatisfait", "Satisfait", None,
                "D'accord", "Oui"
            ]:
                if text:
                    answer_radio(page, text)
                click_page_suivante(page)

            # Email
            page.locator("input[type='text']").last.fill(email)
            page.get_by_role("button", name="Soumettre").click(force=True)

            answer_radio(page, "Non")
            click_page_suivante(page)

            log("🎉 Questionnaire complété")
            browser.close()

        return {"status": "success"}

    except Exception as e:
        print("❌ ERREUR PLAYWRIGHT :", e)
        return {"status": "error", "error": str(e)}
