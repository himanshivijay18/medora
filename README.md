# medora
An intelligent healthcare platform that combines AI-driven symptom assistance, voice and text interaction, and location-based discovery of nearby doctors, clinics, and emergency hospitals.

## Scrape doctor profiles

Doctor scrape scripts are in `scrapper/`, and their CSV inputs and outputs are in `data/`. The profile enricher uses the saved 842-doctor listing in `data/bangalore_doctors_scraped.csv`, then visits each doctor profile associated with a collapsed location count (`+n`) and adds its readable page content as `Profile Details`:

```powershell
python -m pip install -r requirements.txt
python scrapper/scrape_doctor_profiles.py
```

By default, it writes `data/bangalore_doctors_profile_details.csv` and leaves the source listing unchanged. Use `--input`, `--output`, and `--delay` to adjust the files and request pacing. The live listing's pagination action currently returns 404, so this script enriches the existing listing export rather than refreshing the listing itself. Profile fetch failures are recorded in the output status and error columns.

## Scrape Bangalore hospitals and clinics

`scrapper/scrape_hospitals.py` reads Bangalore profile URLs from Narayana Health's hospital sitemap, visits each profile, and saves only the hospital name, address, email, and contact number to `data/bangalore_hospitals_clinics.csv`:

```powershell
python scrapper/scrape_hospitals.py
```

Use `--output` to choose another CSV path or `--delay <seconds>` to adjust request pacing. Any address or contact information not published in the profile may be blank.
