import re
import time

from botasaurus.browser import Driver, browser


def _extract_emails(html: str) -> list[str]:
    pattern = r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
    skip_ext = ('.png', '.jpg', '.svg', '.woff', '.ttf', '.gif', '.webp')
    return list({e for e in re.findall(pattern, html)
                 if not any(e.lower().endswith(x) for x in skip_ext)})


def _safe_text(driver: Driver, selector: str) -> str:
    try:
        return driver.get_text(selector) or ''
    except Exception:
        return ''


def _scrape_email(driver: Driver, website: str) -> str:
    try:
        driver.get(website)
        time.sleep(2)
        emails = _extract_emails(driver.page_html)
        if not emails:
            driver.get(website.rstrip('/') + '/contact')
            time.sleep(2)
            emails = _extract_emails(driver.page_html)
        return emails[0] if emails else ''
    except Exception:
        return ''


def _collect_hrefs(driver: Driver, target: int) -> list[str]:
    """Scroll the search results and collect up to `target` unique place hrefs."""
    seen: set[str] = set()
    hrefs: list[str] = []

    for _ in range(target * 3):
        cards = driver.select_all('a[href*="/maps/place/"]')
        for card in cards:
            try:
                href = card.get_attribute('href')
                if href and href not in seen:
                    seen.add(href)
                    hrefs.append(href)
            except Exception:
                pass

        if len(hrefs) >= target:
            break

        try:
            panel = driver.select('div[role="feed"]')
            if panel:
                driver.run_js('arguments[0].scrollBy(0, 1200)', panel)
                time.sleep(1.5)
            else:
                break
        except Exception:
            break

    return hrefs[:target]


@browser(headless=False)
def scrape_leads(driver: Driver, data):
    keyword   = (data.get('keyword')   or 'car rental').strip()
    location  = (data.get('location')  or 'New York').strip()
    max_leads = int(data.get('max_leads') or 20)

    query      = f'{keyword} in {location}'
    search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"

    print(f'\n[*] Searching: {query}  |  target: {max_leads} leads')

    # Phase 1 — collect hrefs without clicking anything
    driver.get(search_url)
    time.sleep(3)
    hrefs = _collect_hrefs(driver, max_leads)
    print(f'[*] Collected {len(hrefs)} place URLs — now scraping details...')

    # Phase 2 — visit each place URL and scrape
    leads: list[dict] = []
    for href in hrefs:
        try:
            driver.get(href)
            time.sleep(2)

            name = _safe_text(driver, 'h1')
            if not name:
                continue

            phone   = _safe_text(driver, 'button[data-item-id*="phone"] .Io6YTe')
            address = _safe_text(driver, 'button[data-item-id="address"] .Io6YTe')
            rating  = _safe_text(driver, 'div.F7nice span[aria-hidden="true"]')

            reviews_raw = ''
            try:
                raw = _safe_text(driver, 'span[aria-label*="review"]')
                reviews_raw = re.sub(r'[^\d,]', '', raw)
            except Exception:
                pass

            website = ''
            try:
                el = driver.select('a[data-item-id="authority"]')
                if el:
                    website = el.get_attribute('href') or ''
            except Exception:
                pass

            email = _scrape_email(driver, website) if website else ''

            rating_val = None
            if rating:
                try:
                    rating_val = float(rating)
                except ValueError:
                    pass

            reviews_val = None
            if reviews_raw:
                try:
                    reviews_val = int(reviews_raw.replace(',', ''))
                except ValueError:
                    pass

            lead = {
                'name':     name,
                'phone':    phone,
                'email':    email,
                'website':  website,
                'address':  address,
                'rating':   rating_val,
                'reviews':  reviews_val,
                'keyword':  keyword,
                'location': location,
            }
            leads.append(lead)
            print(f'  [{len(leads):>3}] {name} | {phone} | {email or "no email"}')

        except Exception:
            continue

    return leads
