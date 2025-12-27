from playwright.sync_api import sync_playwright
import time

# =========================
# CONFIG
# =========================
URL = "https://customer.kfc-listens.com/jfe/form/SV_88MIR3knTjxpGzs?Q_Language=FR"

RESTAURANT_CODE = "33K79081002"   # Albi
CHECK_NUMBER = "510019"

DAY = "23"
HOUR = "13"
MINUTE = "48"

EMAIL = "willemcornil@gmail.com"

SLOW_MO = 80

# =========================
# UTILS
# =========================
def log(msg):
    print(msg, flush=True)


def click_page_suivante(page, wait=1.2):
    log("➡️ Click Page Suivante")
    btn = page.get_by_role("button", name="Page Suivante")
    btn.wait_for(state="visible", timeout=30000)
    btn.last.scroll_into_view_if_needed()
    time.sleep(0.2)
    btn.last.click(force=True)
    time.sleep(wait)


def find_frame_with_searchbox(page, timeout=30):
    log("🔍 Recherche frame plugin restaurant")
    for _ in range(timeout):
        for frame in page.frames:
            try:
                if frame.locator(
                    "input[data-testid='DebouncedInputField__StyledSearchInput']"
                ).count() > 0:
                    log(f"✅ Frame restaurant trouvé : {frame.url}")
                    return frame
            except:
                pass
        time.sleep(0.5)
    return None


# =========================
# DATE (VERSION STABLE)
# =========================
def remplir_date_heure(page):
    log("📅 Sélection date / heure")

    page.mouse.wheel(0, 2000)
    time.sleep(0.5)

    date_input = page.locator("input[readonly]").first
    date_input.wait_for(state="visible", timeout=30000)
    date_input.scroll_into_view_if_needed()
    date_input.click(force=True)
    time.sleep(1)

    day_cell = page.locator(
        f"span.flatpickr-day:not(.prevMonth):not(.nextMonth):has-text('{DAY}')"
    ).first
    day_cell.wait_for(state="visible", timeout=30000)
    day_cell.click(force=True)
    log(f"✅ Jour {DAY}")

    hour_input = page.locator("input.flatpickr-hour")
    hour_input.click(force=True)
    hour_input.fill(HOUR)
    log(f"✅ Heure {HOUR}")

    minute_input = page.locator("input.flatpickr-minute")
    minute_input.click(force=True)
    minute_input.fill(MINUTE)
    log(f"✅ Minutes {MINUTE}")

    minute_input.press("Enter")
    time.sleep(0.8)


# =========================
# QUESTIONNAIRE
# =========================
def answer_radio_by_text(page, text):
    page.get_by_text(text, exact=True).click(force=True)
    time.sleep(0.2)


# =========================
# EMAIL FINAL
# =========================
def remplir_email_et_soumettre(page):
    log("📧 Dernière page : saisie email")

    email_input = page.locator("input[type='text']").last
    email_input.wait_for(state="visible", timeout=30000)
    email_input.scroll_into_view_if_needed()
    time.sleep(0.3)

    email_input.click(force=True)
    email_input.fill(EMAIL)
    log("✅ Email rempli")

    time.sleep(0.5)

    log("📤 Soumission du questionnaire")
    submit_btn = page.get_by_role("button", name="Soumettre")
    submit_btn.wait_for(state="visible", timeout=30000)
    submit_btn.scroll_into_view_if_needed()
    time.sleep(0.3)
    submit_btn.click(force=True)

    log("🎉 Questionnaire envoyé avec succès")


# =========================
# MAIN
# =========================
def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            slow_mo=SLOW_MO
        )
        page = browser.new_page()

        # PAGE 0
        log("➡️ Ouverture")
        page.goto(URL, timeout=60000)
        time.sleep(4)

        # PAGE 1
        log("➡️ PAGE 1")
        click_page_suivante(page)

        # PAGE 2
        log("➡️ PAGE 2")
        click_page_suivante(page)

        # PAGE 3 — RESTAURANT
        log("➡️ PAGE 3 : restaurant")
        frame = find_frame_with_searchbox(page)
        if not frame:
            raise Exception("❌ Frame restaurant introuvable")

        search = frame.locator(
            "input[data-testid='DebouncedInputField__StyledSearchInput']"
        )
        search.click()
        search.fill(RESTAURANT_CODE)
        search.press("Enter")
        time.sleep(1)

        radios = frame.locator("input[type='radio']")
        radios.first.wait_for(state="visible", timeout=30000)
        radios.first.click(force=True)
        log("✅ Albi sélectionné")

        time.sleep(0.6)
        click_page_suivante(page)

        # PAGE 4 — CHECK + DATE
        log("➡️ PAGE 4 : ticket & date")
        page.locator("input.text-input").first.fill(CHECK_NUMBER)
        log("✅ Check rempli")

        remplir_date_heure(page)
        click_page_suivante(page)

        # PAGE INTERMÉDIAIRE
        if page.get_by_text("Commençons l’enquête").count() > 0:
            log("➡️ Page intermédiaire détectée")
            click_page_suivante(page)

        # QUESTIONNAIRE
        log("➡️ QUESTIONNAIRE")

        answer_radio_by_text(page, "Borne")
        click_page_suivante(page)

        answer_radio_by_text(page, "Sur place")
        click_page_suivante(page)

        answer_radio_by_text(page, "Satisfait")
        click_page_suivante(page)

        click_page_suivante(page)  # page texte inutile

        answer_radio_by_text(page, "Facile")
        click_page_suivante(page)

        answer_radio_by_text(page, "Satisfait")
        click_page_suivante(page)

        answer_radio_by_text(page, "Satisfait")
        click_page_suivante(page)

        answer_radio_by_text(page, "Très satisfait")
        click_page_suivante(page)

        answer_radio_by_text(page, "Ni satisfait ni insatisfait")
        click_page_suivante(page)

        answer_radio_by_text(page, "Satisfait")
        click_page_suivante(page)

        click_page_suivante(page)  # page texte inutile

        answer_radio_by_text(page, "D'accord")
        click_page_suivante(page)

        answer_radio_by_text(page, "Oui")
        click_page_suivante(page)


        # EMAIL FINAL
        remplir_email_et_soumettre(page)

        # COLONEL CLUB
        log("➡️ Programme fidélité")
        answer_radio_by_text(page, "Non")
        click_page_suivante(page)



        time.sleep(30)
        browser.close()


if __name__ == "__main__":
    main()
