# FoodWise Guide

A free, mobile-friendly web app that shows how long common foods keep in the **pantry, fridge and freezer**,
how to spot spoilage, and whether the food you bought or opened is still good.

Built with Streamlit. Storage times come from the USDA FoodKeeper dataset.

## Features

- Search 650+ foods or filter by category
- Pantry, fridge and freezer times, including "after opening" and "after thawing" where available
- "Is it still good?" date checker with a clear verdict
- Signs of spoilage and a safety tip for each food group
- Clean, responsive design that works well on phones

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Run the tests:

```bash
pip install pytest
pytest
```

## Deploy for free on Streamlit Community Cloud

1. Open https://share.streamlit.io and sign in with GitHub.
2. Choose **Create app**, select this repository, branch `main`, main file `app.py`.
3. Click **Deploy**.

## Keeping the app awake

Community Cloud puts apps to sleep after about 12 hours without visitors. This repository includes a scheduled
GitHub Actions workflow (`.github/workflows/keepalive.yml`) that opens the app in a real browser every 6 hours and
clicks the wake-up button if the app is asleep.

1. Put the address of your deployed app in the `APP_URL` file.
2. Open the **Actions** tab and run **Keep app awake** once to check that it works.

This reduces sleeping a lot, but it cannot be guaranteed, because it depends on the hosting platform.

## Data and disclaimer

- Storage times: USDA FSIS FoodKeeper (public domain).
- Spoilage signs and tips are general food-safety guidance.
- Times are guidelines, not guarantees. The date printed on the pack always comes first.
- This project is informational only. It is not medical advice and not official guidance.
