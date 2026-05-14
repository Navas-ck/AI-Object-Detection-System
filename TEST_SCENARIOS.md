# Test Scenarios for Verification

Use these descriptions to test the verification logic with your uploaded image (Samsung Galaxy S24 Ultra).

## 1. Matching Scenario (Expected: Match)

**Product Name:** Samsung Galaxy S24 Ultra
**Description:**
> This is a Samsung Galaxy S24 Ultra smartphone in Titanium Grey. It features a distinct boxy design with sharp corners and a flat display. The back panel houses a quad-camera setup with individual camera rings. It also includes the S Pen stylus shown next to the device.

**API JSON (`productInfo`):**
```json
{
  "productName": "Samsung Galaxy S24 Ultra",
  "purchasedDate": "2024-01-24",
  "warranty": "1 Year Standard",
  "description": "This is a Samsung Galaxy S24 Ultra smartphone in Titanium Grey. It features a distinct boxy design with sharp corners and a flat display. The back panel houses a quad-camera setup with individual camera rings. It also includes the S Pen stylus shown next to the device."
}
```

## 2. Non-Matching Scenario (Expected: No Match)

**Product Name:** iPhone 15 Pro
**Description:**
> A smartphone with rounded corners and a titanium frame. It features a triple-camera system arranged in a triangle on a square bump. The screen has a Dynamic Island cutout at the top.

**API JSON (`productInfo`):**
```json
{
  "productName": "iPhone 15 Pro",
  "purchasedDate": "2023-09-22",
  "warranty": "AppleCare+",
  "description": "A smartphone with rounded corners and a titanium frame. It features a triple-camera system arranged in a triangle on a square bump. The screen has a Dynamic Island cutout at the top."
}
```
