BREW92° — Makkah Clock Tower website
=====================================

What this is
------------
A static website: one HTML page plus a "media" folder (video loops and images).
It needs no database, no PHP and no build step. Any web host can serve it.

Files
-----
index.html            the page
media/hero_live.mp4   entrance video loop (first screen)
media/room_*.mp4      bar / baristas / counter / moments loops
media/*.jpg           poster images shown while the videos load
media/beans/*.jpg     coffee bean bag photos for the shop section

How to publish it (pick one)
----------------------------
A) A sub-page of brew92.com (simplest)
   Upload the "index.html" file and the "media" folder to a new folder on the
   brew92.com server, for example /makkah/
   Address: https://www.brew92.com/makkah/

B) A subdomain, e.g. makkah.brew92.com
   1. Create the subdomain in your hosting panel or DNS.
   2. Upload "index.html" and the "media" folder to its web root.
   Address: https://makkah.brew92.com/

Keep "index.html" and "media" in the same folder, because the paths are relative.
HTTPS is recommended. It is free with most hosts (Let's Encrypt).

Things to check after upload
----------------------------
- Videos play on iPhone. They are muted and set to playsinline, so they autoplay.
- On phones the videos show as full 16:9 frames with the text below them.
- Bean photos are in media/beans/ (copies of your shop photos, resized to 1000 px).
- The "Checkout" button opens https://www.brew92.com/products (your existing shop).
- Prices come from the Makkah (Clock Tower) PDF menu and the online shop as of
  29 Nov 2026. To edit them, change the MENU, SIG and BEANS lists in index.html.
- WhatsApp: {{PHONE}}. Instagram: @brew92cafe.

Where to use the link
---------------------
Instagram bio, Google Maps listing, WhatsApp Business profile, a QR code on the counter.
