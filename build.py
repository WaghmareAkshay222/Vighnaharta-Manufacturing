#!/usr/bin/env python3
"""
Vighnaharta Glass — static site generator.

Edit the CONFIG block (contact details, domain, form ID) or the content below,
then run:   python3 build.py
Every page in ./site is regenerated as plain static HTML (no dependencies).
"""
import hashlib
import json
import os
from datetime import date
from html import escape

# =====================================================================
# CONFIG — fill these in before launch. Empty values render as
# a visible "To be confirmed" badge so nothing invented ever ships.
# =====================================================================
PHONE = ""            # e.g. "+91 98XXX XXXXX"
EMAIL = ""            # e.g. "info@yourdomain.com"
WHATSAPP = ""         # digits only, with country code, e.g. "9198XXXXXXXX" (floating button appears once set)
ADDRESS = ""          # full office / factory address
SITE_URL = "https://vighnaharta-manufacturing.netlify.app"          # used for canonical URLs + sitemap
FORM_ACTION = "https://formspree.io/f/YOUR_FORM_ID"  # Formspree endpoint for the enquiry form

COMPANY = "Vighnaharta Glass"
TAGLINE = "Crafting Quality Glassware. Connecting Global Businesses."
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")


def _asset_version():
    """Short hash of the CSS + JS, added as ?v= so browsers fetch fresh files after every change."""
    h = hashlib.md5()
    for rel in ("assets/css/style.css", "assets/js/main.js"):
        path = os.path.join(OUT, rel)
        if os.path.exists(path):
            with open(path, "rb") as f:
                h.update(f.read())
    return h.hexdigest()[:8]


ASSET_VER = _asset_version()


def tbc(text="To be confirmed"):
    return f'<span class="tbc">{text}</span>'


# =====================================================================
# Icons (inline SVG, stroke = currentColor)
# =====================================================================
ICON_PATHS = {
    "custom": '<path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6"/>',
    "oem": '<path d="M20.6 13.4l-7.2 7.2a2 2 0 01-2.8 0L2 12V2h10l8.6 8.6a2 2 0 010 2.8z"/><circle cx="7" cy="7" r="1.5"/>',
    "print": '<path d="M6 9V2h12v7M6 18H4a2 2 0 01-2-2v-5a2 2 0 012-2h16a2 2 0 012 2v5a2 2 0 01-2 2h-2"/><path d="M6 14h12v8H6z"/>',
    "palette": '<path d="M12 2a10 10 0 000 20c1.1 0 2-.9 2-2 0-.5-.2-1-.5-1.3-.3-.4-.5-.8-.5-1.3 0-1.1.9-2 2-2h2.4A5.6 5.6 0 0022 9.8C22 5.5 17.5 2 12 2z"/><circle cx="7.5" cy="10.5" r="1"/><circle cx="10.5" cy="6.5" r="1"/><circle cx="15.5" cy="7.5" r="1"/>',
    "box": '<path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 010 20M12 2a15 15 0 000 20"/>',
    "shield": '<path d="M12 2l8 4v6c0 5-3.5 9-8 10-4.5-1-8-5-8-10V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "layers": '<path d="M12 2l10 5-10 5L2 7z"/><path d="M2 17l10 5 10-5M2 12l10 5 10-5"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "users": '<path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.9M16 3.1a4 4 0 010 7.8"/>',
    "hotel": '<path d="M3 21h18M5 21V5a2 2 0 012-2h10a2 2 0 012 2v16M9 7h1M14 7h1M9 11h1M14 11h1M9 15h1M14 15h1M10 21v-3h4v3"/>',
    "cafe": '<path d="M17 8h1a4 4 0 010 8h-1M3 8h14v9a4 4 0 01-4 4H7a4 4 0 01-4-4z"/><path d="M6 1v3M10 1v3M14 1v3"/>',
    "bar": '<path d="M8 22h8M12 11v11M3 3h18l-9 8z"/>',
    "bottle": '<path d="M10 2h4v4l2 3v12a1 1 0 01-1 1H9a1 1 0 01-1-1V9l2-3z"/><path d="M8 13h8"/>',
    "liquor": '<path d="M9 2h6M10 2v5l-3 4v10a1 1 0 001 1h8a1 1 0 001-1V11l-3-4V2"/><path d="M7 15h10"/>',
    "store": '<path d="M3 9l1.5-5h15L21 9M3 9v11h18V9M3 9h18M9 20v-6h6v6"/>',
    "candle": '<path d="M12 3c-1.5 2-2 3-2 4a2 2 0 004 0c0-1-.5-2-2-4z"/><path d="M9 11h6v10H9zM6 21h12"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 01-2.2 2 19.8 19.8 0 01-8.6-3.1 19.5 19.5 0 01-6-6A19.8 19.8 0 012.1 4.2 2 2 0 014.1 2h3a2 2 0 012 1.7c.1.9.4 1.8.7 2.7a2 2 0 01-.5 2.1L8 9.8a16 16 0 006 6l1.3-1.3a2 2 0 012.1-.4c.9.3 1.8.6 2.7.7a2 2 0 011.7 2z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M22 6l-10 7L2 6"/>',
    "pin": '<path d="M21 10c0 7-9 13-9 13S3 17 3 10a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/>',
    "briefcase": '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 00-2-2h-4a2 2 0 00-2 2v16"/>',
    "eye": '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8S1 12 1 12z"/><circle cx="12" cy="12" r="3"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "spark": '<path d="M12 2v4M12 18v4M4.9 4.9l2.8 2.8M16.3 16.3l2.8 2.8M2 12h4M18 12h4M4.9 19.1l2.8-2.8M16.3 7.7l2.8-2.8"/>',
}


def icon(name):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICON_PATHS[name]}</svg>')


def badge(name):
    return f'<div class="icon-badge">{icon(name)}</div>'


# =====================================================================
# Glass product illustrations (placeholders until real photography)
# =====================================================================
_uid = [0]


def glass_svg(kind, label=""):
    _uid[0] += 1
    g = f"gl{_uid[0]}"
    defs = (f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="#ffffff" stop-opacity=".95"/>'
            '<stop offset=".55" stop-color="#d8ecfc" stop-opacity=".85"/>'
            '<stop offset="1" stop-color="#9ccbf2" stop-opacity=".9"/></linearGradient></defs>')
    S = 'stroke="#14329A" stroke-width="2.5" stroke-linejoin="round"'
    HL = 'stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".85" fill="none"'
    shapes = {
        "bottle": f'<path d="M50 8h20v9h-2v22c0 6 22 14 22 34v71c0 6-4 10-10 10H40c-6 0-10-4-10-10V73c0-20 22-28 22-34V17h-2z" fill="url(#{g})" {S}/>'
                  '<rect x="34" y="88" width="52" height="36" rx="4" fill="#1E8C3A" opacity=".85"/>'
                  '<path d="M44 96h32M48 104h24M44 112h32" stroke="#fff" stroke-width="2" opacity=".8"/>'
                  f'<path d="M38 80v56" {HL}/>',
        "whisky": f'<path d="M20 58h80l-6 86c0 4-3 6-7 6H33c-4 0-7-2-7-6z" fill="url(#{g})" {S}/>'
                  '<path d="M23.4 100h73.2l-3 42c0 2-2 4-4 4H30.4c-2 0-4-2-4-4z" fill="#F08A1C" opacity=".75"/>'
                  '<rect x="46" y="84" width="24" height="24" rx="4" transform="rotate(14 58 96)" fill="#fff" opacity=".75" stroke="#4FA6E8" stroke-width="1.5"/>'
                  f'<path d="M30 68l4 68" {HL}/>',
        "juice": f'<path d="M30 22h60l-8 124c0 3-3 6-6 6H44c-3 0-6-3-6-6z" fill="url(#{g})" {S}/>'
                 '<path d="M32.4 58h55.2l-5.6 86c0 2-2 4-4 4H42c-2 0-4-2-4-4z" fill="#F08A1C" opacity=".8"/>'
                 '<circle cx="86" cy="24" r="15" fill="#FFB547" stroke="#D9740A" stroke-width="2"/>'
                 '<path d="M86 12v24M74 24h24M78 16l16 16M94 16L78 32" stroke="#D9740A" stroke-width="1.2" opacity=".6"/>'
                 f'<path d="M40 32l5 108" {HL}/>',
        "water": f'<path d="M28 30h64l-6 114c0 4-3 6-6 6H40c-3 0-6-2-6-6z" fill="url(#{g})" {S}/>'
                 '<path d="M30.2 72h59.6l-3.8 72c0 2-2 4-4 4H38c-2 0-4-2-4-4z" fill="#4FA6E8" opacity=".55"/>'
                 '<circle cx="52" cy="96" r="3" fill="#fff" opacity=".8"/><circle cx="66" cy="112" r="2" fill="#fff" opacity=".8"/>'
                 f'<path d="M38 40l4 100" {HL}/>',
        "candle": '<path d="M60 20c-6 9-8 14-8 19a8 8 0 0016 0c0-5-2-10-8-19z" fill="#F08A1C"/>'
                  '<path d="M60 30c-2.5 4-3.5 6-3.5 9a3.5 3.5 0 007 0c0-3-1-5-3.5-9z" fill="#FFD27A"/>'
                  '<path d="M60 47v14" stroke="#14329A" stroke-width="2"/>'
                  f'<rect x="22" y="56" width="76" height="96" rx="12" fill="url(#{g})" {S}/>'
                  '<rect x="29" y="66" width="62" height="80" rx="8" fill="#FFF4E0" opacity=".95"/>'
                  '<rect x="29" y="92" width="62" height="28" fill="#14329A" opacity=".85"/>'
                  '<path d="M40 102h40M46 110h28" stroke="#fff" stroke-width="2" opacity=".9"/>'
                  f'<path d="M33 70v68" {HL}/>',
        "bowl": f'<path d="M8 66h104c0 36-23 62-52 62S8 102 8 66z" fill="url(#{g})" {S}/>'
                '<circle cx="44" cy="62" r="11" fill="#1E8C3A" opacity=".85"/>'
                '<circle cx="63" cy="58" r="12" fill="#F08A1C" opacity=".9"/>'
                '<circle cx="80" cy="63" r="10" fill="#D23B3B" opacity=".8"/>'
                f'<ellipse cx="60" cy="66" rx="52" ry="8" fill="none" {S}/>'
                f'<path d="M22 84c4 15 12 26 24 33" {HL}/>'
                f'<rect x="40" y="127" width="40" height="9" rx="3" fill="url(#{g})" {S}/>',
        "tumbler": f'<path d="M24 26h72l-10 118c0 4-3 6-6 6H40c-3 0-6-2-6-6z" fill="url(#{g})" {S}/>'
                   '<path d="M27 62h66l-7 82c0 2-2 4-4 4H38c-2 0-4-2-4-4z" fill="#1E8C3A" opacity=".35"/>'
                   '<path d="M45 26l3 124M60 26v124M75 26l-3 124" stroke="#4FA6E8" stroke-width="1.6" opacity=".7"/>'
                   f'<path d="M33 36l6 100" {HL}/>',
        "drinkware": f'<path d="M32 12h56c0 36-11 58-28 60-17-2-28-24-28-60z" fill="url(#{g})" {S}/>'
                     '<path d="M34.5 40h51c-2.5 18-11 29.5-25.5 30.5C45.5 69.5 37 58 34.5 40z" fill="#8E1B3A" opacity=".75"/>'
                     f'<path d="M60 72v58" {S} stroke-width="3"/>'
                     f'<ellipse cx="60" cy="136" rx="26" ry="7" fill="url(#{g})" {S}/>'
                     f'<path d="M40 20c0 16 3 28 8 38" {HL}/>',
    }
    aria = f'role="img" aria-label="{escape(label)}"' if label else 'aria-hidden="true"'
    return f'<svg viewBox="0 0 120 160" xmlns="http://www.w3.org/2000/svg" {aria}>{defs}{shapes[kind]}</svg>'


def hero_svg():
    globe = ('<g fill="none" stroke="#1E8C3A" stroke-width="3" opacity=".75">'
             '<circle cx="200" cy="190" r="150"/><ellipse cx="200" cy="190" rx="70" ry="150"/>'
             '<ellipse cx="200" cy="190" rx="150" ry="55"/><path d="M50 190h300M200 40v300"/></g>')
    swoosh = ('<path d="M30 300 C 120 250, 260 200, 380 190" stroke="#F08A1C" stroke-width="9" fill="none" stroke-linecap="round"/>'
              '<path d="M20 322 C 130 268, 270 220, 390 210" stroke="#1E8C3A" stroke-width="9" fill="none" stroke-linecap="round"/>')
    plane = '<path d="M318 70l40-14-6 6 22 2-4 6-20 2-10 14h-6l4-12-14 2z" fill="#14329A"/>'
    b = glass_svg("bottle")
    w = glass_svg("whisky")
    t = glass_svg("water")
    return ('<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg" role="img" '
            'aria-label="Illustration of glass bottles and drinkware in front of a globe">'
            f'{globe}{plane}'
            f'<svg x="78" y="70" width="140" height="250" viewBox="0 0 120 160">{b.split(">", 1)[1]}'
            f'<svg x="196" y="150" width="120" height="170" viewBox="0 0 120 160">{w.split(">", 1)[1]}'
            f'<svg x="150" y="190" width="80" height="140" viewBox="0 0 120 160">{t.split(">", 1)[1]}'
            f'{swoosh}</svg>')


# =====================================================================
# Content: products
# =====================================================================
PRODUCTS = [
    dict(slug="glass-bottles", name="Glass Bottles", art="bottle",
         card="Functional and stylish glass bottles designed for beverage, food and packaging applications. Available with customisation options to meet different business requirements.",
         list_desc=["Glass bottles offer an attractive and practical packaging solution for various beverage and product applications.",
                    "At Vighnaharta Glass, we offer glass bottle solutions for businesses looking for functional designs, quality finishes and customisation possibilities."],
         apps=["Beverage Packaging", "Food Packaging", "Liquor & Beverage Brands", "Retail Packaging"],
         h1="Glass Bottle Manufacturer & Supplier in Pune, India",
         sub="Quality Glass Bottles for Packaging and Beverage Applications.",
         body=["Vighnaharta Glass offers glass bottle solutions for businesses seeking functional, attractive and customisable packaging products.",
               "Our glass bottles are suitable for different commercial applications, including food and beverage packaging, liquor brands and retail products.",
               "We understand that packaging plays an important role in product presentation and brand identity. Therefore, we support customised product requirements based on design, specifications and branding needs."],
         feat_title="Why Choose Our Glass Bottles?",
         feats=["Custom Design Possibilities", "Branding & Printing Options", "Suitable Packaging Solutions", "Bulk Order Support", "Flexible MOQ Options"],
         cta="Enquire About Glass Bottles",
         extra_spec=("Neck finish / closure options", None)),
    dict(slug="whisky-glasses", name="Whisky Glasses", art="whisky",
         card="Elegant whisky glasses designed to enhance premium beverage presentation in bars, hotels, restaurants and hospitality spaces.",
         list_desc=["Enhance beverage presentation with stylish whisky glasses designed for premium hospitality and barware requirements.",
                    "Our collection caters to hotels, restaurants, bars, clubs and liquor-related businesses looking for distinctive glassware."],
         apps=["Hotels & Resorts", "Premium Bars", "Restaurants & Lounges", "Liquor Brands", "Corporate Gifting"],
         h1="Premium Whisky Glass Manufacturer & Supplier in Pune",
         sub="Elevating Beverage Presentation with Elegant Glassware.",
         body=["Vighnaharta Glass offers whisky glasses designed for hospitality businesses, premium bars, restaurants, clubs and liquor brands.",
               "Our glassware solutions focus on attractive designs, comfortable handling and distinctive beverage presentation.",
               "From standard whisky glasses to customised branded glassware, we help businesses explore products suitable for their requirements."],
         feat_title="Key Features",
         feats=["Elegant Glassware Designs", "Custom Logo Printing", "Decorative Finishes", "OEM Manufacturing Options", "Bulk Supply Solutions"],
         cta="Enquire About Whisky Glasses"),
    dict(slug="juice-glasses", name="Juice Glasses", art="juice",
         card="Contemporary juice glasses combining attractive designs with everyday functionality for cafés, restaurants and beverage businesses.",
         list_desc=["Designed for refreshing beverage experiences, our juice glasses combine attractive presentation with everyday usability.",
                    "Suitable for businesses that require functional and stylish glassware for beverage service."],
         apps=["Juice Bars", "Restaurants", "Cafés", "Hotels", "Catering Businesses"],
         h1="Juice Glass Manufacturer & Supplier in Pune, India",
         sub="Stylish Glassware for Refreshing Beverage Experiences.",
         body=["Vighnaharta Glass offers juice glasses for cafés, restaurants, hotels and beverage businesses.",
               "Our product range is designed to complement different beverage presentation styles while meeting commercial glassware requirements.",
               "Whether you need standard juice glasses or customised branded products, we offer flexible solutions to explore."],
         feat_title="Applications",
         feats=["Juice Bars", "Cafés & Restaurants", "Hotels & Resorts", "Catering Services", "Beverage Businesses"],
         cta="Request a Quote"),
    dict(slug="water-glasses", name="Water Glasses", art="water",
         card="Versatile drinking glasses suitable for hotels, restaurants, catering services and everyday tableware requirements.",
         list_desc=["Water glasses are an essential part of dining and hospitality experiences. Our product range focuses on practical designs and versatile applications."],
         apps=["Hotels", "Restaurants", "Banquet Halls", "Catering Services", "Retail Tableware"],
         h1="Water Glass Manufacturer & Supplier in Pune",
         sub="Everyday Functionality Meets Elegant Tableware.",
         body=["Water glasses are an essential part of dining and hospitality environments.",
               "Vighnaharta Glass provides water glass solutions for restaurants, hotels, catering businesses and retail customers.",
               "Our collection focuses on versatile designs and practical applications for different dining environments."],
         feat_title="Product Benefits",
         feats=["Versatile Designs", "Hospitality Applications", "Custom Branding Options", "Bulk Procurement Support", "Flexible Order Quantities"],
         cta="Enquire Now"),
    dict(slug="candle-glasses", name="Candle Glasses", art="candle",
         card="Decorative glass containers designed for candle brands, home décor businesses and gifting applications.",
         list_desc=["Create attractive candle presentations with decorative glass containers suitable for home décor and candle manufacturing businesses.",
                    "Our candle glass solutions can support different branding and decoration requirements."],
         apps=["Candle Manufacturers", "Home Décor Brands", "Gift Shops", "Lifestyle Retailers", "Interior Décor Businesses"],
         h1="Candle Glass Manufacturer & Supplier in Pune, India",
         sub="Custom Glass Containers for Decorative Candle Products.",
         body=["Vighnaharta Glass offers candle glass solutions for candle manufacturers, home décor brands, lifestyle businesses and gifting companies.",
               "We understand that the glass container is an important part of candle product presentation.",
               "Our customisation services help businesses explore different designs, colours and decorative finishes."],
         feat_title="Customisation Options",
         feats=["Different Product Designs", "Custom Colours", "Decorative Finishes", "Branding Options", "Packaging Solutions"],
         cta="Discuss Custom Candle Glass Requirements"),
    dict(slug="glass-bowls", name="Glass Bowls", art="bowl",
         card="Practical and stylish glass bowls for serving, storage, display and hospitality applications.",
         list_desc=["Our glass bowls are designed for practical use and attractive presentation across residential and commercial environments."],
         apps=["Hotels & Restaurants", "Food Serving", "Retail Stores", "Home Décor", "Gifting Businesses"],
         h1="Glass Bowl Manufacturer & Supplier in Pune",
         sub="Functional and Attractive Glass Bowls for Every Setting.",
         body=["Vighnaharta Glass provides glass bowls suitable for hospitality, food serving, home décor and retail applications.",
               "Our glass bowl solutions focus on practical usability and attractive product presentation.",
               "We cater to businesses looking for standard and customised glass bowl requirements."],
         feat_title="Applications",
         feats=["Restaurants & Hotels", "Food Serving", "Home Décor", "Retail & Wholesale", "Gifting Collections"],
         cta="Get Product Details"),
    dict(slug="tumblers", name="Tumblers", art="tumbler",
         card="A versatile collection of glass tumblers suitable for water, juices, mocktails and other beverages.",
         list_desc=["Discover versatile glass tumblers designed for serving water, juices, mocktails and other beverages.",
                    "Suitable for everyday hospitality requirements as well as premium dining environments."],
         apps=["Bars & Restaurants", "Hotels", "Cafés", "Retail Businesses", "Beverage Brands"],
         h1="Glass Tumbler Manufacturer & Supplier in Pune, India",
         sub="Versatile Glass Tumblers for Modern Beverage Service.",
         body=["Vighnaharta Glass offers glass tumblers suitable for hotels, restaurants, bars, cafés and retail businesses.",
               "Designed for different beverage-serving applications, our tumblers combine functionality with attractive presentation.",
               "Businesses can explore custom branding and decoration possibilities for their product requirements."],
         feat_title="Key Highlights",
         feats=["Multiple Design Possibilities", "Custom Printing Options", "Hospitality Applications", "OEM Solutions", "Bulk Supply"],
         cta="Enquire About Tumblers"),
    dict(slug="drinkware", name="Drinkware", art="drinkware",
         card="A wide selection of glass drinkware designed for hospitality businesses, retailers and commercial buyers.",
         list_desc=["Explore glass drinkware solutions that combine functionality and attractive presentation.",
                    "Our drinkware range caters to different business needs, from everyday beverage service to premium hospitality applications."],
         apps=["Hospitality", "Food & Beverage", "Bars & Clubs", "Retail & Wholesale", "Gifting"],
         h1="Glass Drinkware Manufacturer & Supplier in Pune",
         sub="Complete Glassware Solutions for Beverage Businesses.",
         body=["Vighnaharta Glass provides a versatile range of glass drinkware for commercial and hospitality applications.",
               "Our products are suitable for businesses looking for quality drinking glasses with attractive designs and customisation possibilities.",
               "From everyday beverage service to premium hospitality requirements, we support different glassware sourcing needs."],
         feat_title="Our Drinkware Solutions Include",
         feats=["Water Glasses", "Juice Glasses", "Whisky Glasses", "Glass Tumblers", "Custom Drinkware"],
         cta="Explore Our Drinkware Collection"),
]

SERVICES = [
    dict(id="custom-manufacturing", name="Custom Glass Manufacturing", icon="custom",
         short="Product development according to your specifications.",
         h2="Glass Products Designed Around Your Requirements",
         body=["Every business has unique product requirements. Our custom glass manufacturing solutions are focused on helping customers achieve the desired product appearance, functionality and specifications.",
               "Whether you require specialised glass bottles, premium drinkware or decorative glass products, we work to understand your expectations and explore suitable manufacturing solutions."],
         list_title="Key Capabilities",
         items=["Custom Product Designs", "Shape & Size Specifications", "Product Development Support", "Custom Glassware Requirements", "Bulk Manufacturing Solutions"]),
    dict(id="oem-manufacturing", name="OEM Manufacturing", icon="oem",
         short="Glassware solutions developed for your brand.",
         h2="OEM Glass Manufacturing for Your Brand",
         body=["Build your own glassware product range with OEM manufacturing solutions.",
               "We support businesses looking for customised glass products developed according to their brand requirements.",
               "Our OEM solutions are suitable for retailers, distributors, hospitality brands and businesses looking to expand their product portfolios."],
         list_title="Key Capabilities",
         items=["Brand-Specific Product Requirements", "Custom Designs", "Product Branding", "Bulk Order Support", "Business-Specific Solutions"]),
    dict(id="glass-printing", name="Glass Printing", icon="print",
         short="Custom logo printing and branding.",
         h2="Custom Glass Printing & Branding Solutions",
         body=["Make your glass products more recognisable with customised printing and branding.",
               "Our glass printing services help businesses explore different ways to display their brand identity on glass products."],
         list_title="Applications",
         items=["Company Logos", "Brand Names", "Promotional Glassware", "Hospitality Branding", "Custom Printed Products"]),
    dict(id="colouring-decoration", name="Colouring & Decoration", icon="palette",
         short="Attractive finishes for distinctive products.",
         h2="Enhance Your Glass Products with Unique Finishes",
         body=["The right colour and finish can transform an ordinary glass product into a distinctive brand experience.",
               "We offer glass colouring and decoration solutions to support businesses looking for attractive and customised product appearances."],
         list_title="Customisation Possibilities",
         items=["Coloured Glass Finishes", "Decorative Designs", "Frosted Appearance", "Custom Product Aesthetics", "Brand-Specific Finishes"]),
    dict(id="packaging", name="Packaging Solutions", icon="box",
         short="Suitable packaging for safe handling and transportation.",
         h2="Packaging Solutions for Safe Product Handling",
         body=["Glass products require suitable packaging to support safe storage, handling and transportation.",
               "We provide packaging solutions based on product type, order requirements and transportation needs."],
         list_title="Our packaging approach focuses on",
         items=["Product Protection", "Suitable Packaging Formats", "Bulk Order Packaging", "Transportation Readiness", "Export Packaging Requirements"]),
    dict(id="global-shipping", name="Global Shipping & Export", icon="globe",
         short="Reliable shipping coordination for domestic and international orders.",
         h2="Connecting Indian Glassware with International Markets",
         body=["Vighnaharta Glass serves customers across more than 20 countries.",
               "We support domestic and international business requirements with a focus on dependable order coordination and shipping solutions.",
               "Our export-oriented approach helps businesses source glass products from India for their respective markets."],
         list_title="Key Focus Areas",
         items=["International Order Coordination", "Export Packaging", "Shipping Coordination", "Bulk Supply Requirements", "Global Customer Support"]),
]

WHY = [
    ("custom", "Customised Solutions", "We understand that every business has different requirements. We offer product customisation based on design, specifications and branding needs."),
    ("layers", "Flexible MOQ", "Our flexible minimum order quantity options help businesses explore suitable procurement solutions."),
    ("shield", "Quality Commitment", "We focus on product quality, consistency and attention to detail throughout the supply process."),
    ("clock", "Timely Delivery", "We value your business timelines and work towards ensuring reliable order fulfilment."),
    ("globe", "Global Business Reach", "We serve customers across more than 20 countries, supporting businesses with glassware supply and export solutions."),
    ("users", "Customer-Focused Approach", "We believe in transparent communication, understanding customer requirements and building long-term business relationships."),
]

INDUSTRIES = [
    ("hotel", "Hotels & Hospitality"), ("cafe", "Restaurants & Cafés"), ("bar", "Bars & Clubs"),
    ("bottle", "Food & Beverage Packaging"), ("liquor", "Liquor & Beverage Industries"),
    ("store", "Retail & Wholesale Businesses"), ("candle", "Home Décor & Candle Brands"),
]

PROCESS = ["Enquiry", "Requirement Discussion", "Design & Sampling", "Approval", "Production", "Quality Check & Packing", "Shipping"]

BLOG_TOPICS = [
    ("Buying Guide", "How to Choose the Right Glass Manufacturer for Your Business"),
    ("Packaging", "Glass vs Plastic Packaging: Which Is Better for Your Brand?"),
    ("Customisation", "Benefits of Custom Glass Manufacturing for Businesses"),
    ("Branding", "How Custom Printed Glassware Helps Build Brand Identity"),
    ("Hospitality", "Different Types of Glassware Used in Hotels and Restaurants"),
    ("Packaging", "Why Glass Bottles Are a Popular Choice for Beverage Packaging"),
    ("Buying Guide", "How to Select the Right Glass Tumblers for Your Restaurant"),
    ("Packaging", "Importance of Quality Packaging for Glass Products"),
    ("OEM", "OEM Glass Manufacturing: A Guide for New Brands"),
    ("Export", "Glassware Export from India: Opportunities for International Buyers"),
    ("Buying Guide", "How to Choose the Right Candle Glass for Your Brand"),
    ("Trends", "Latest Glassware Design Trends for Hospitality Businesses"),
]


# =====================================================================
# Layout
# =====================================================================
def head(title, desc, path, root, jsonld=None):
    canonical = f"{SITE_URL}/{path}" if path != "index.html" else f"{SITE_URL}/"
    ld = ""
    for block in (jsonld or []):
        ld += f'<script type="application/ld+json">{json.dumps(block, ensure_ascii=False)}</script>\n'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#14329A">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{COMPANY}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL}/assets/img/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,500&family=Inter:wght@400;500;600&family=Montserrat:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/css/style.css?v={ASSET_VER}">
{ld}</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
"""


def header(root, active):
    def cur(key):
        return ' aria-current="page"' if key == active else ""
    prod_links = "".join(f'<li><a href="{root}products/{p["slug"]}.html">{p["name"]}</a></li>' for p in PRODUCTS)
    serv_links = "".join(f'<li><a href="{root}services.html#{s["id"]}">{s["name"]}</a></li>' for s in SERVICES)
    contact_bit = f'<a href="mailto:{EMAIL}">{EMAIL}</a>' if EMAIL else f'<a href="{root}contact.html">Request a quote →</a>'
    return f"""<div class="topbar"><div class="container">
  <span>Glass Manufacturer, Supplier &amp; Exporter · Pune, India</span>
  <span>Serving customers in 20+ countries · {contact_bit}</span>
</div></div>
<div class="tricolour" aria-hidden="true"></div>
<header class="site-header">
  <nav class="container nav" aria-label="Main">
    <a class="brand" href="{root}index.html" aria-label="{COMPANY} home"><img src="{root}assets/img/logo.png" alt="{COMPANY} logo" width="640" height="273"></a>
    <button class="nav-toggle" aria-controls="nav-menu" aria-expanded="false" aria-label="Open menu"><span></span><span></span><span></span></button>
    <div class="nav-menu" id="nav-menu">
      <ul class="nav-links">
        <li><a href="{root}index.html"{cur("home")}>Home</a></li>
        <li><a href="{root}about.html"{cur("about")}>About Us</a></li>
        <li class="has-dropdown"><a href="{root}products.html"{cur("products")}>Our Products ▾</a><ul class="dropdown">{prod_links}</ul></li>
        <li class="has-dropdown"><a href="{root}services.html"{cur("services")}>Our Services ▾</a><ul class="dropdown">{serv_links}</ul></li>
        <li><a href="{root}blog.html"{cur("blog")}>Blog</a></li>
        <li><a href="{root}contact.html"{cur("contact")}>Contact Us</a></li>
        <li class="nav-cta"><a class="btn btn--accent" href="{root}contact.html">Get a Quote</a></li>
      </ul>
    </div>
  </nav>
</header>
<main id="main">
"""


def footer(root):
    prod = "".join(f'<li><a href="{root}products/{p["slug"]}.html">{p["name"]}</a></li>' for p in PRODUCTS)
    serv = "".join(f'<li><a href="{root}services.html#{s["id"]}">{s["name"]}</a></li>' for s in SERVICES)
    contact = [f'<li>{ADDRESS or "Pune, Maharashtra, India"}</li>']
    if PHONE:
        contact.append(f'<li><a href="tel:{PHONE.replace(" ", "")}">{PHONE}</a></li>')
    if EMAIL:
        contact.append(f'<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>')
    contact.append(f'<li><a href="{root}contact.html">Send an enquiry →</a></li>')
    wa = ""
    if WHATSAPP:
        wa = (f'<a class="wa-float" href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">'
              '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3a13 13 0 00-11.2 19.6L3 29l6.6-1.7A13 13 0 1016 3zm0 23.7c-2 0-4-.5-5.7-1.6l-.4-.2-3.9 1 1-3.8-.3-.4A10.7 10.7 0 1116 26.7zm5.9-8c-.3-.2-1.9-1-2.2-1-.3-.1-.5-.2-.7.2l-1 1.2c-.2.2-.4.2-.7.1a8.8 8.8 0 01-4.4-3.8c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 00-.9.4 3.6 3.6 0 00-1.1 2.7 6.3 6.3 0 001.3 3.3 14.3 14.3 0 005.5 4.8c2 .9 2.8 1 3.8.8.6-.1 1.9-.8 2.2-1.5.3-.7.3-1.4.2-1.5l-.6-.3z"/></svg></a>')
    year = max(2026, date.today().year)
    return f"""</main>
<footer class="site-footer">
  <div class="container footer-grid">
    <div class="footer-about">
      <a class="footer-logo" href="{root}index.html"><img src="{root}assets/img/logo.png" alt="{COMPANY}" width="640" height="273" loading="lazy"></a>
      <p class="footer-tag">Your Trusted Partner for Glass Manufacturing &amp; Customised Glassware Solutions.</p>
      <p>Based in Pune, India, we provide glass bottles, premium drinkware, customised glass products and OEM manufacturing solutions for domestic and international businesses.</p>
    </div>
    <div><h4>Quick Links</h4><ul>
      <li><a href="{root}index.html">Home</a></li><li><a href="{root}about.html">About Us</a></li>
      <li><a href="{root}products.html">Our Products</a></li><li><a href="{root}services.html">Our Services</a></li>
      <li><a href="{root}blog.html">Blog</a></li><li><a href="{root}contact.html">Contact Us</a></li></ul></div>
    <div><h4>Our Products</h4><ul>{prod}</ul></div>
    <div><h4>Our Services</h4><ul>{serv}</ul></div>
    <div><h4>Contact</h4><ul>{"".join(contact)}</ul></div>
  </div>
  <div class="footer-bottom"><div class="container">
    <span>© {year} {COMPANY}. All Rights Reserved.</span>
    <span><a href="{root}privacy-policy.html">Privacy Policy</a> | <a href="{root}terms.html">Terms &amp; Conditions</a></span>
  </div></div>
</footer>
{wa}
<script src="{root}assets/js/main.js?v={ASSET_VER}" defer></script>
</body>
</html>
"""


def cta_band(h2, text, buttons, root):
    btns = "".join(f'<a class="btn {cls}" href="{root}{href}">{label}</a>' for label, href, cls in buttons)
    return f"""<section class="section"><div class="container"><div class="cta-band reveal">
  <h2>{h2}</h2>{"".join(f"<p>{t}</p>" for t in text)}
  <div class="btn-row">{btns}</div>
</div></div></section>"""


def page_hero(h1, tagline, paras, crumbs, root, buttons=None):
    crumb_html = f'<a href="{root}index.html">Home</a>'
    for label, href in crumbs:
        crumb_html += '<span aria-hidden="true">/</span>' + (f'<a href="{root}{href}">{label}</a>' if href else f'<span aria-current="page">{label}</span>')
    btns = ""
    if buttons:
        btns = '<div class="btn-row mt-1">' + "".join(f'<a class="btn {c}" href="{root}{h}">{l}</a>' for l, h, c in buttons) + "</div>"
    tag = f'<p class="tagline">{tagline}</p>' if tagline else ""
    return f"""<section class="page-hero"><div class="container">
  <nav class="breadcrumb" aria-label="Breadcrumb">{crumb_html}</nav>
  <h1>{h1}</h1>{tag}{"".join(f"<p>{p}</p>" for p in paras)}{btns}
</div></section>"""


def breadcrumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE_URL}/{u}"}
                                for i, (n, u) in enumerate(items)]}


ORG_LD = {
    "@context": "https://schema.org", "@type": "Organization", "name": COMPANY,
    "url": SITE_URL, "logo": f"{SITE_URL}/assets/img/logo.png", "slogan": TAGLINE,
    "description": "Glass manufacturer, supplier and exporter in Pune, India, offering glass bottles, drinkware, candle glasses, bowls and customised OEM glassware.",
    "address": {"@type": "PostalAddress", "addressLocality": "Pune", "addressRegion": "Maharashtra", "addressCountry": "IN"},
}
if EMAIL:
    ORG_LD["email"] = EMAIL
if PHONE:
    ORG_LD["telephone"] = PHONE


def write(path, html):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(html)


# =====================================================================
# Pages
# =====================================================================
# Each product has up to three photo views, one per place it appears, so no
# photo is ever shown twice on the site:
#   view 0 = home page card, view 1 = Products page, view 2 = its own product page.
# Files: products/<slug>.jpg, products/<slug>-2.jpg, products/<slug>-3.jpg.
# Available files are handed out in that order; a place with no photo left
# shows the SVG illustration instead of repeating a photo.
PRODUCT_VIEW_FILES = ("{slug}", "{slug}-2", "{slug}-3")


def _find_img(name):
    for ext in ("webp", "jpg", "jpeg", "png"):
        rel = f"assets/img/{name}.{ext}"
        if os.path.exists(os.path.join(OUT, rel)):
            return rel
    return None


def product_visual(p, root, view, lazy=True):
    found = [r for r in (_find_img("products/" + f.format(slug=p["slug"])) for f in PRODUCT_VIEW_FILES) if r]
    if view < len(found):
        load = ' loading="lazy"' if lazy else ""
        return f'<img class="photo" src="{root}{found[view]}" alt="{escape(p["name"])} by {COMPANY}" width="1200" height="900"{load}>'
    return glass_svg(p["art"], p["name"])


def site_photo(name, alt, root, lazy=True):
    """<img> for site/assets/img/<name>.(webp|jpg|jpeg|png) if it exists, else None."""
    for ext in ("webp", "jpg", "jpeg", "png"):
        rel = f"assets/img/{name}.{ext}"
        if os.path.exists(os.path.join(OUT, rel)):
            load = ' loading="lazy"' if lazy else ""
            ver = int(os.path.getmtime(os.path.join(OUT, rel)))  # new file → new URL, no stale browser cache
            return f'<img class="photo" src="{root}{rel}?v={ver}" alt="{escape(alt)}" width="1200" height="900"{load}>'
    return None


def product_by_slug(slug):
    return next(p for p in PRODUCTS if p["slug"] == slug)


def product_card(p, root, heading="h3"):
    return f"""<a class="card product-card reveal" href="{root}products/{p['slug']}.html">
  <div class="thumb">{product_visual(p, root, 0)}</div>
  <div class="body"><{heading}>{p['name']}</{heading}><p>{p['card']}</p><span class="more">View details</span></div>
</a>"""


HERO_STATS = """  <div class="photo-hero__stats"><div class="container">
    <div><strong>20+</strong><span>Countries served</span></div>
    <div><strong>8</strong><span>Product categories</span></div>
    <div><strong>6</strong><span>Manufacturing &amp; finishing services</span></div>
  </div></div>"""


def photo_hero(root, img_name, img_alt, crumb, eyebrow, h1, script, lead, buttons, note=None):
    """Full-width photo banner with the heading on the dark left side (About, Products, Services).
    Photo: site/assets/img/<img_name>.jpg (ultra-wide 2:1, dark empty left side). Falls back to flat navy."""
    bg = _find_img(img_name)
    img = (f'<img class="photo-hero__bg" src="{root}{bg}" alt="{escape(img_alt)}" '
           f'width="2400" height="1200" fetchpriority="high">') if bg else ""
    btns = "".join(f'<a class="btn {c}" href="{h if h.startswith("#") else root + h}">{l}</a>' for l, h, c in buttons)
    return f"""<section class="photo-hero" aria-labelledby="page-title">{img}
  <div class="container photo-hero__inner">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="{root}index.html">Home</a><span aria-hidden="true">/</span><span aria-current="page">{crumb}</span></nav>
    <span class="photo-hero__eyebrow">{eyebrow}</span>
    <h1 id="page-title">{h1}</h1>
    <p class="photo-hero__script">{script}</p>
    <p class="photo-hero__lead">{lead}</p>{f'<p class="photo-hero__note">{note}</p>' if note else ""}
    <div class="btn-row">{btns}</div>
  </div>
{HERO_STATS}
</section>"""


def about_hero(root):
    return photo_hero(root, "about-hero", f"Crystal glassware on display at {COMPANY}", "About Us",
                      "About Us · Pune, India", "About Vighnaharta Glass", "the remover of obstacles",
                      "Delivering Glass Manufacturing Solutions with Quality and Commitment.",
                      [("Get a Quote", "contact.html", "btn--accent"), ("View Products", "products.html", "btn--ghost-light")])


def hero_banner(root):
    """Home hero: a slim full-width photo banner with "the art of / CRYSTAL" lettering,
    then the headline and intro in a clean section below.
    Photo: site/assets/img/hero-banner.jpg (ultra-wide, empty dark left side for the lettering)."""
    bg = _find_img("hero-banner")
    img = (f'<img class="art-banner__bg" src="{root}{bg}" alt="Premium crystal glassware by {COMPANY}" '
           f'width="2400" height="1200" fetchpriority="high">') if bg else ""
    return f"""<section class="art-banner" aria-label="The art of crystal">{img}
  <div class="container art-banner__inner">
    <p class="art-banner__text"><span class="art-banner__script">the art of</span><span class="art-banner__word">Crystal</span></p>
  </div>
</section>
<section class="home-intro"><div class="container home-intro__grid">
  <div>
    <span class="eyebrow">Pune, India · Exporting to 20+ countries</span>
    <h1>Premium Glass Manufacturer &amp; Exporter in Pune, India</h1>
    <p class="tagline">Crafting Quality Glassware for Businesses Worldwide.</p>
  </div>
  <div>
    <p>Vighnaharta Glass is a glass manufacturing and supply company based in Pune, India, offering a wide range of premium glass products for hospitality, beverage, retail and packaging industries.</p>
    <p>From elegant glass bottles to premium drinkware, we deliver quality glassware solutions with custom designs, flexible order quantities and reliable supply.</p>
    <div class="btn-row">
      <a class="btn btn--primary" href="products.html">Explore Our Products</a>
      <a class="btn btn--accent" href="contact.html">Get a Quote</a>
    </div>
  </div>
  <div class="home-intro__stats">
    <div><strong>20+</strong><span>Countries served</span></div>
    <div><strong>8</strong><span>Product categories</span></div>
    <div><strong>6</strong><span>Manufacturing &amp; finishing services</span></div>
  </div>
</div></section>"""


def build_home():
    root = ""
    products = "".join(product_card(p, root) for p in PRODUCTS)
    services = "".join(f'<a class="card reveal" href="services.html#{s["id"]}" style="color:inherit">{badge(s["icon"])}<h3>{s["name"]}</h3><p>{s["short"]}</p></a>' for s in SERVICES)
    why = "".join(f'<div class="card reveal">{badge(i)}<h3>{t}</h3><p>{d}</p></div>' for i, t, d in WHY)
    inds = "".join(f'<div class="industry reveal">{badge(i)}<span>{t}</span></div>' for i, t in INDUSTRIES)
    steps = "".join(f"<li>{s}</li>" for s in PROCESS)
    html = head(f"{COMPANY} | Premium Glass Manufacturer & Exporter in Pune, India",
                "Vighnaharta Glass is a glass manufacturer, supplier & exporter in Pune, India: glass bottles, whisky, juice & water glasses, candle glasses, bowls, tumblers and custom OEM glassware for businesses worldwide.",
                "index.html", root, [ORG_LD])
    html += header(root, "home")
    html += f"""
{hero_banner(root)}

<section class="section"><div class="container split">
  <div class="glass-panel glass-panel--art reveal">{site_photo("home-about", "Glassware by " + COMPANY, root) or glass_svg("whisky", "Whisky glass")}</div>
  <div class="reveal">
    <span class="eyebrow">About Vighnaharta Glass</span>
    <h2>Your Trusted Partner for Quality Glassware</h2>
    <p>At Vighnaharta Glass, we believe that every glass product represents quality, functionality and design. We specialise in manufacturing, supplying and exporting a diverse range of glass products designed to meet the evolving requirements of businesses.</p>
    <p>Our product portfolio includes glass bottles, whisky glasses, juice glasses, water glasses, candle glasses, glass bowls, tumblers and other drinkware solutions.</p>
    <p>With a customer-focused approach, we offer customised manufacturing, OEM solutions and decorative finishing services to help businesses create products that match their brand identity.</p>
    <a class="btn btn--ghost mt-1" href="about.html">More About Us</a>
  </div>
</div></section>

<section class="section section--ice"><div class="container">
  <div class="section-head"><span class="eyebrow">Our Product Range</span><h2>Explore Our Premium Glass Collection</h2></div>
  <div class="grid grid-4">{products}</div>
  <div class="center mt-2"><a class="btn btn--primary" href="products.html">View All Products</a></div>
</div></section>

<section class="section"><div class="container">
  <div class="section-head"><span class="eyebrow">Manufacturing &amp; Customisation</span><h2>Complete Glass Manufacturing Solutions Under One Roof</h2>
  <p class="lead">We provide flexible glass manufacturing and finishing solutions to meet different business and branding requirements.</p></div>
  <div class="grid grid-3">{services}</div>
</div></section>

<section class="section section--ice"><div class="container">
  <div class="section-head"><span class="eyebrow">Why Choose Vighnaharta Glass?</span><h2>Quality, Customisation and Reliability</h2></div>
  <div class="grid grid-3">{why}</div>
</div></section>

<section class="section section--navy"><div class="container">
  <div class="section-head"><span class="eyebrow">Industries We Serve</span><h2>Glassware Solutions for Multiple Industries</h2></div>
  <div class="grid grid-4">{inds}</div>
</div></section>

<section class="section"><div class="container">
  <div class="section-head"><span class="eyebrow">How We Work</span><h2>From Enquiry to Delivery</h2>
  <p class="lead">A clear, step-by-step process, so you know what happens at every stage of your order.</p></div>
  <ol class="process reveal">{steps}</ol>
</div></section>

<section class="section section--ice"><div class="container split">
  <div class="reveal">
    <span class="eyebrow">Global Presence</span>
    <h2>Connecting Quality Glassware with Global Markets</h2>
    <p>From Pune, India, Vighnaharta Glass serves customers across more than 20 countries. We aim to make quality glass products accessible to businesses through customised solutions, dependable supply and export-oriented services.</p>
    <a class="btn btn--ghost mt-1" href="services.html#global-shipping">Global Shipping &amp; Export</a>
  </div>
  <div class="presence reveal">
    <div class="presence-stat">20+</div>
    <p>Countries served from Pune, India</p>
  </div>
</div></section>
"""
    html += cta_band("Looking for a Reliable Glass Manufacturing Partner?",
                     ["Whether you need customised glassware, bulk glass products or OEM manufacturing solutions, Vighnaharta Glass is ready to understand your requirements.",
                      "Let's create the right glassware solution for your business."],
                     [("Contact Us Today", "contact.html", "btn--light"), ("Request a Quote", "contact.html", "btn--accent")], root)
    html += footer(root)
    write("index.html", html)


def build_about():
    root = ""
    diff = [("users", "Customer-Centric Approach", "We understand customer requirements before recommending suitable glassware solutions."),
            ("custom", "Product Customisation", "We support businesses looking for customised product designs, branding and decorative finishes."),
            ("shield", "Quality-Focused Operations", "We emphasise consistency and attention to detail in our products and services."),
            ("layers", "Flexible Business Solutions", "We understand the requirements of businesses of different sizes and offer flexible procurement options."),
            ("globe", "International Reach", "We serve customers across more than 20 countries with a focus on dependable supply and export coordination.")]
    diff_html = "".join(f'<div class="card reveal">{badge(i)}<h3>{t}</h3><p>{d}</p></div>' for i, t, d in diff)
    values = ["Quality and Reliability", "Customer Satisfaction", "Transparency", "Continuous Improvement", "Innovation and Customisation", "Long-Term Business Relationships"]
    html = head(f"About Us | {COMPANY}, Pune",
                "Learn about Vighnaharta Glass, a Pune-based glass manufacturing, supplying and exporting company serving businesses across 20+ countries.",
                "about.html", root, [ORG_LD, breadcrumb_ld([("Home", ""), ("About Us", "about.html")])])
    html += header(root, "about")
    html += about_hero(root)
    html += f"""
<section class="section"><div class="container split">
  <div class="reveal">
    <span class="eyebrow">Who We Are</span>
    <h2>A Pune-Based Glass Manufacturer, Supplier &amp; Exporter</h2>
    <p>Vighnaharta Glass is a Pune-based glass manufacturing, supplying and exporting company focused on delivering quality glass products for businesses across different industries.</p>
    <p>We offer an extensive product range, including glass bottles, whisky glasses, juice glasses, water glasses, candle glasses, glass bowls, tumblers and drinkware.</p>
    <p>Our approach combines product functionality, design flexibility and customer-oriented service. We work with businesses looking for dependable glassware solutions for hospitality, beverage, packaging, retail and other commercial applications.</p>
  </div>
  <div class="glass-panel glass-panel--art reveal">{site_photo("about", "Glassware by " + COMPANY, root) or glass_svg("bottle", "Glass bottle")}</div>
</div></section>

<section class="section section--ice"><div class="container split split--top">
  <div class="reveal">
    <span class="eyebrow">Our Journey</span>
    <h2>Building Better Glassware Solutions</h2>
    <p>At Vighnaharta Glass, our focus is to understand the changing requirements of the glassware market and provide solutions that meet business expectations.</p>
    <p>From standard glass products to customised manufacturing requirements, we aim to support customers at every stage of their product sourcing journey.</p>
    <p>Our presence across more than 20 countries reflects our commitment to serving customers beyond geographical boundaries.</p>
  </div>
  <div class="glass-panel reveal">
    <span class="eyebrow">The Name Behind Our Promise</span>
    <h3>Vighnaharta: “The Remover of Obstacles”</h3>
    <p style="color:var(--muted)">Vighnaharta is one of the names of Lord Ganesha, the remover of obstacles. It reflects what we aim to do for our customers: take the obstacles out of sourcing quality glassware from India.</p>
  </div>
</div></section>

<section class="section"><div class="container grid grid-2">
  <div class="card mv-card reveal">{badge("eye")}<h3>Our Vision</h3><p>To become a trusted name in the glass manufacturing and supply industry by delivering quality products, innovative designs and reliable business solutions.</p></div>
  <div class="card mv-card green reveal">{badge("target")}<h3>Our Mission</h3><p>To provide businesses with dependable glassware solutions through customer-focused service, product customisation, quality commitment and timely delivery.</p></div>
</div></section>

<section class="section section--ice"><div class="container">
  <div class="section-head"><span class="eyebrow">Our Strengths</span><h2>What Makes Us Different?</h2></div>
  <div class="grid grid-3">{diff_html}</div>
</div></section>

<section class="section section--navy"><div class="container center">
  <div class="section-head"><span class="eyebrow">Our Core Values</span><h2>The Principles That Guide Us</h2></div>
  <ul class="chips" style="justify-content:center">{"".join(f"<li>{v}</li>" for v in values)}</ul>
</div></section>
"""
    html += cta_band("Let's Build a Long-Term Business Partnership",
                     ["Partner with Vighnaharta Glass for glass products and customised manufacturing solutions that match your business requirements."],
                     [("Get in Touch", "contact.html", "btn--accent")], root)
    html += footer(root)
    write("about.html", html)


def build_products():
    root = ""
    blocks = ""
    for i, p in enumerate(PRODUCTS):
        art = f'<div class="glass-panel glass-panel--art reveal">{product_visual(p, root, 1)}</div>'
        text = f"""<div class="reveal">
    <span class="service-num">{i + 1:02d}</span>
    <h2>{p['name']}</h2>{"".join(f"<p>{t}</p>" for t in p['list_desc'])}
    <h3 class="mt-1">Applications</h3>
    <ul class="chips">{"".join(f"<li>{a}</li>" for a in p['apps'])}</ul>
    <div class="btn-row mt-2"><a class="btn btn--primary" href="products/{p['slug']}.html">View {p['name']}</a>
    <a class="btn btn--ghost" href="contact.html?product={p['slug']}">Enquire</a></div>
  </div>"""
        inner = art + text if i % 2 == 0 else text + art
        cls = "section" + (" section--ice" if i % 2 else "")
        blocks += f'<section class="{cls} service-block" id="{p["slug"]}"><div class="container split">{inner}</div></section>'
    html = head(f"Glass Products | Bottles, Drinkware & Candle Glasses | {COMPANY}",
                "Explore glass bottles, whisky glasses, juice glasses, water glasses, candle glasses, glass bowls, tumblers and drinkware from Vighnaharta Glass, Pune.",
                "products.html", root, [breadcrumb_ld([("Home", ""), ("Our Products", "products.html")])])
    html += header(root, "products")
    jump = "".join(f'<li><a href="#{p["slug"]}">{p["name"]}</a></li>' for p in PRODUCTS)
    html += photo_hero(root, "products-hero", f"Premium glass products by {COMPANY}", "Our Products",
                       "Our Products · 8 Categories", "Premium Glass Products Manufacturer &amp; Supplier", "crafted to be noticed",
                       "Explore a diverse collection of glass products designed for hospitality, beverage, packaging, retail and decorative applications.",
                       [("Get a Quote", "contact.html", "btn--accent"), ("Our Services", "services.html", "btn--ghost-light")])
    html += f'<section class="section" style="padding-bottom:0"><div class="container"><ul class="chips" style="justify-content:center">{jump}</ul></div></section>'
    html += blocks
    html += cta_band("Need Glass Products Designed for Your Brand?",
                     ["We understand that standard products may not always meet specific business requirements.",
                      "Our customisation options help businesses explore different product designs, finishes, branding and packaging possibilities."],
                     [("Discuss Your Requirements", "contact.html", "btn--accent")], root)
    html += footer(root)
    write("products.html", html)


def build_services():
    root = ""
    blocks = ""
    for i, s in enumerate(SERVICES):
        photo = site_photo(f"services/{s['id']}", f"{s['name']} by {COMPANY}", root)
        if photo:
            art = f'<div class="glass-panel glass-panel--art reveal">{photo}</div>'
        else:  # no photo of its own yet: show the service icon rather than reuse a photo
            art = f'<div class="glass-panel glass-panel--art glass-panel--icon reveal"><div class="icon-lg">{icon(s["icon"])}</div></div>'
        text = f"""<div class="reveal">
    <span class="service-num">{i + 1:02d} · {s['name'].upper()}</span>
    <h2>{s['h2']}</h2>{"".join(f"<p>{t}</p>" for t in s['body'])}
    <h3 class="mt-1">{s['list_title']}</h3>
    <ul class="check-list cols-2">{"".join(f"<li>{x}</li>" for x in s['items'])}</ul>
  </div>"""
        inner = text + art if i % 2 == 0 else art + text
        cls = "section" + (" section--ice" if i % 2 else "")
        blocks += f'<section class="{cls} service-block" id="{s["id"]}"><div class="container split">{inner}</div></section>'
    jump = "".join(f'<li><a href="#{s["id"]}">{s["name"]}</a></li>' for s in SERVICES)
    html = head(f"Glass Manufacturing & Customisation Services | {COMPANY}",
                "Custom glass manufacturing, OEM manufacturing, glass printing, colouring & decoration, packaging and global shipping services from Vighnaharta Glass, Pune.",
                "services.html", root, [breadcrumb_ld([("Home", ""), ("Our Services", "services.html")])])
    html += header(root, "services")
    html += photo_hero(root, "services-hero", f"Glass manufacturing and finishing at {COMPANY}", "Our Services",
                       "Our Services · Concept to Delivery", "Complete Glass Manufacturing &amp; Customisation Services", "from concept to crystal",
                       "From product concepts to customised glassware solutions, Vighnaharta Glass supports businesses with a range of manufacturing and finishing services.",
                       [("Get a Quote", "contact.html", "btn--accent"), ("View Products", "products.html", "btn--ghost-light")])
    html += f'<section class="section" style="padding-bottom:0"><div class="container"><ul class="chips" style="justify-content:center">{jump}</ul></div></section>'
    html += blocks
    html += cta_band("Let's Discuss Your Glass Manufacturing Requirements",
                     ["Tell us about your product specifications, order quantities and customisation requirements.",
                      "Our team will help you explore suitable glassware solutions."],
                     [("Request a Custom Quote", "contact.html", "btn--accent")], root)
    html += footer(root)
    write("services.html", html)


def build_product_detail(p):
    root = "../"
    path = f"products/{p['slug']}.html"
    name_l = p["name"].lower()
    specs = [("Capacities / sizes", tbc()),
             ("Glass colours", tbc()),
             ("Decoration options", "Logo printing, colouring, frosted and decorative finishes"),
             ("Customisation", "Custom designs, shapes and sizes, OEM manufacturing"),
             ("Minimum order quantity", f"Flexible MOQ options {tbc('Exact MOQ to be confirmed')}"),
             ("Packaging", f"Bulk and export packaging {tbc('Pack sizes to be confirmed')}"),
             ("Supply", "Domestic and international (20+ countries)")]
    if p.get("extra_spec"):
        specs.insert(2, (p["extra_spec"][0], tbc()))
    spec_rows = "".join(f"<tr><th scope='row'>{k}</th><td>{v}</td></tr>" for k, v in specs)
    faqs = [(f"Can I get {name_l} printed with my company logo?",
             f"Yes. Our glass printing service covers company logos, brand names and promotional designs, and we also offer colouring and decorative finishes for {name_l}."),
            ("What is the minimum order quantity?",
             "We offer flexible MOQ options. The exact quantity depends on the product, design and level of customisation. Share your requirement and we will recommend the best option."),
            (f"Do you export {name_l} outside India?",
             "Yes. Vighnaharta Glass serves customers across more than 20 countries and handles export packaging and shipping coordination for international orders."),
            ("Can you develop a custom design for my brand?",
             "Yes. Through our custom and OEM manufacturing services, we work with you on shape, size, finish and branding to develop products that match your specifications.")]
    faq_html = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faqs)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    related = "".join(
        f'<li><a href="{o["slug"]}.html"{" aria-current=page" if o is p else ""}>{o["name"]}<span>→</span></a></li>' for o in PRODUCTS)
    html = head(f"{p['h1']} | {COMPANY}",
                f"{p['sub']} {p['body'][0]}"[:158],
                path, root, [breadcrumb_ld([("Home", ""), ("Our Products", "products.html"), (p["name"], path)]), faq_ld])
    html += header(root, "products")
    html += f"""<section class="page-hero"><div class="container split">
  <div>
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="../index.html">Home</a><span aria-hidden="true">/</span><a href="../products.html">Our Products</a><span aria-hidden="true">/</span><span aria-current="page">{p['name']}</span></nav>
    <h1>{p['h1']}</h1>
    <p class="tagline">{p['sub']}</p>
    <p>{p['body'][0]}</p>
    <div class="btn-row mt-1"><a class="btn btn--accent" href="../contact.html?product={p['slug']}">{p['cta']}</a>
    <a class="btn btn--ghost" href="#specifications">View Specifications</a></div>
  </div>
  <div class="glass-panel glass-panel--art">{product_visual(p, root, 2, lazy=False)}</div>
</div></section>

<section class="section"><div class="container split split--top split--main">
  <div>
    <div class="reveal">
      <h2>{p['name']} for Your Business</h2>
      {"".join(f"<p>{t}</p>" for t in p['body'][1:])}
      <h3 class="mt-2">{p['feat_title']}</h3>
      <ul class="check-list cols-2">{"".join(f"<li>{f}</li>" for f in p['feats'])}</ul>
      <h3 class="mt-2">Applications</h3>
      <ul class="chips">{"".join(f"<li>{a}</li>" for a in p['apps'])}</ul>
    </div>
    <div class="mt-2 reveal" id="specifications" style="scroll-margin-top:110px">
      <h2>Specifications</h2>
      <table class="spec-table">{spec_rows}</table>
    </div>
    <div class="mt-2 faq reveal">
      <h2>Frequently Asked Questions</h2>
      {faq_html}
    </div>
  </div>
  <aside class="sidebar-card">
    <div class="card" style="margin-bottom:1.2rem">
      <h3>Our Products</h3>
      <ul class="related">{related}</ul>
    </div>
    <div class="cta-band cta-band--side">
      <h3>Get a Quote for {p['name']}</h3>
      <p>Share your design, quantity and branding requirements. Our team will get back to you.</p>
      <a class="btn btn--accent" href="../contact.html?product={p['slug']}">Request a Quote</a>
    </div>
  </aside>
</div></section>
"""
    html += cta_band("Looking for a Reliable Glass Manufacturing Partner?",
                     ["Whether you need customised glassware, bulk glass products or OEM manufacturing solutions, Vighnaharta Glass is ready to understand your requirements."],
                     [(p["cta"], f"contact.html?product={p['slug']}", "btn--accent"), ("Explore Our Services", "services.html", "btn--light")], root)
    html += footer(root)
    write(path, html)


def build_blog():
    root = ""
    cards = "".join(f'<article class="card blog-card reveal"><div class="meta">{c}</div><h3>{t}</h3><span class="soon">Article coming soon</span></article>' for c, t in BLOG_TOPICS)
    html = head(f"Blog | Glass Industry Insights | {COMPANY}",
                "Glass industry insights from Vighnaharta Glass: glass manufacturing, product selection, packaging trends, customisation and export guides.",
                "blog.html", root, [breadcrumb_ld([("Home", ""), ("Blog", "blog.html")])])
    html += header(root, "blog")
    html += photo_hero(root, "blog-hero", f"Glassware design notes at {COMPANY}", "Blog",
                       "Blog · Insights &amp; Updates", "Glass Industry Insights &amp; Latest Updates", "notes from the glass studio",
                       "Explore useful information about glass manufacturing, product selection, packaging trends, customisation and industry developments.",
                       [("Get a Quote", "contact.html", "btn--accent"), ("View Products", "products.html", "btn--ghost-light")])
    html += f'<section class="section"><div class="container"><div class="grid grid-3">{cards}</div></div></section>'
    html += cta_band("Looking for Glass Manufacturing Solutions?",
                     ["Explore our products and services or connect with our team to discuss your requirements."],
                     [("Contact Vighnaharta Glass", "contact.html", "btn--accent"), ("View Products", "products.html", "btn--light")], root)
    html += footer(root)
    write("blog.html", html)


def build_contact():
    root = ""
    opts = "".join(f'<option value="{p["slug"]}">{p["name"]}</option>' for p in PRODUCTS)

    def item(ic, label, value):
        return f'<div class="contact-item">{badge(ic)}<div><strong>{label}</strong>{value}</div></div>'
    phone = f'<a href="tel:{PHONE.replace(" ", "")}">{PHONE}</a>' if PHONE else tbc()
    email = f'<a href="mailto:{EMAIL}">{EMAIL}</a>' if EMAIL else tbc()
    addr = ADDRESS or f'Pune, Maharashtra, India<br>{tbc("Full address to be confirmed")}'
    why = ["Product Range Across Multiple Categories", "Custom Glass Manufacturing", "OEM Solutions", "Flexible MOQ Options", "Domestic and International Supply"]

    def field(id_, label, kind="text", req=False, full=False, extra="", ph=""):
        r = ' <span class="req">*</span>' if req else ""
        required = " required" if req else ""
        cls = "field full" if full else "field"
        err = f'<span class="error" id="{id_}-err">Please enter a valid {label.lower()}.</span>' if req else ""
        desc = f' aria-describedby="{id_}-err"' if req else ""
        if kind == "textarea":
            ctl = f'<textarea id="{id_}" name="{id_}"{required}{desc} placeholder="{ph}"></textarea>'
        elif kind == "select":
            ctl = f'<select id="{id_}" name="{id_}"{required}{desc}><option value="">Select a product</option>{opts}<option value="multiple">Multiple products</option><option value="other">Other / not sure</option></select>'
        else:
            ctl = f'<input id="{id_}" name="{id_}" type="{kind}"{required}{desc}{extra} placeholder="{ph}">'
        return f'<div class="{cls}"><label for="{id_}">{label}{r}</label>{ctl}{err}</div>'

    form = "".join([
        field("name", "Full Name", req=True, extra=' autocomplete="name"'),
        field("company", "Company Name", extra=' autocomplete="organization"'),
        field("email", "Email Address", "email", req=True, extra=' autocomplete="email"'),
        field("phone", "Phone Number", "tel", req=True, extra=' autocomplete="tel"', ph="Include country code"),
        field("country", "Country", req=True, extra=' autocomplete="country-name"'),
        field("product", "Product Interested In", "select", req=True),
        field("quantity", "Required Quantity", ph="e.g. 5,000 pieces"),
        field("customisation", "Customisation Requirements", ph="e.g. logo printing, colour, custom shape"),
        field("message", "Message", "textarea", req=True, full=True, ph="Tell us about your requirements: sizes, designs, timelines…"),
    ])
    html = head(f"Contact Us | Get a Quote | {COMPANY}, Pune",
                "Contact Vighnaharta Glass for glass bottles, drinkware, custom glass products and OEM manufacturing. Send your enquiry and get a quote.",
                "contact.html", root, [ORG_LD, breadcrumb_ld([("Home", ""), ("Contact Us", "contact.html")])])
    html += header(root, "contact")
    html += photo_hero(root, "contact-hero", f"Glassware ready for export at {COMPANY}", "Contact Us",
                       "Contact Us · Pune, India", "Get in Touch with Vighnaharta Glass", "let's create something beautiful",
                       "Let's Discuss Your Glass Manufacturing Requirements.",
                       [("Send an Enquiry", "#enquiry-form", "btn--accent"), ("View Products", "products.html", "btn--ghost-light")],
                       note="Looking for glass bottles, premium drinkware, customised glass products or OEM manufacturing solutions? "
                            "Connect with Vighnaharta Glass. Our team is ready to understand your requirements and help you explore suitable glassware solutions.")
    html += f"""
<section class="section"><div class="container split split--top split--form">
  <div>
    <div class="card">
      <h2 style="font-size:1.4rem">Contact Information</h2>
      {item("briefcase", "Company", f"{COMPANY}<br>Glass Manufacturer, Supplier &amp; Exporter")}
      {item("pin", "Location", addr)}
      {item("phone", "Phone", phone)}
      {item("mail", "Email", email)}
      {item("globe", "Global Reach", "Customers across 20+ countries")}
    </div>
    <div class="card mt-1">
      <h3>Why Contact Us?</h3>
      <ul class="check-list">{"".join(f"<li>{w}</li>" for w in why)}</ul>
    </div>
  </div>
  <div class="glass-panel">
    <h2>Send Us Your Enquiry</h2>
    <p class="form-note">Please share your requirements, and our team will get in touch with you. Fields marked <span style="color:#C2410C">*</span> are required.</p>
    <form id="enquiry-form" action="{FORM_ACTION}" method="POST" novalidate>
      <input type="hidden" name="_subject" value="New enquiry: Vighnaharta Glass website">
      <div class="hp" aria-hidden="true"><label for="website">Website</label><input id="website" name="website" tabindex="-1" autocomplete="off"></div>
      <div class="form-grid">{form}</div>
      <p class="form-note mt-1">By submitting, you agree to our <a href="privacy-policy.html">Privacy Policy</a>.</p>
      <button class="btn btn--accent" type="submit">Submit Enquiry</button>
      <div class="form-status" id="form-status" role="status" aria-live="polite"></div>
    </form>
  </div>
</div></section>
"""
    html += footer(root)
    write("contact.html", html)


def build_legal(path, title, desc, sections, intro):
    root = ""
    body = "".join(intro)
    for h, content in sections:
        body += f"<h2>{h}</h2>{content}"
    html = head(f"{title} | {COMPANY}", desc, path, root)
    html += header(root, None)
    html += page_hero(title, None, [], [(title, None)], root)
    html += f'<section class="section"><div class="container narrow legal">{body}</div></section>'
    html += footer(root)
    write(path, html)


def ul(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def build_privacy():
    build_legal("privacy-policy.html", "Privacy Policy",
                "Privacy Policy of Vighnaharta Glass: how we collect, use and protect information shared through our website.",
                [("Information We Collect", "<p>We may collect the following information when visitors interact with our website:</p>" +
                  ul(["Name", "Company Name", "Email Address", "Contact Number", "Country", "Product Enquiry Details", "Other information voluntarily submitted through contact forms."])),
                 ("How We Use Your Information", "<p>The information collected may be used to:</p>" +
                  ul(["Respond to product enquiries.", "Share product and service information.", "Prepare quotations.", "Process business enquiries.", "Improve our website and customer experience.", "Communicate relevant business updates."])),
                 ("Information Protection", "<p>We take reasonable measures to protect the information submitted through our website against unauthorised access, misuse or disclosure.</p>"),
                 ("Third-Party Links", "<p>Our website may contain links to third-party websites. We are not responsible for their privacy practices or content.</p>"),
                 ("Policy Updates", "<p>We may update this Privacy Policy whenever necessary. Visitors are encouraged to review this page periodically.</p>"),
                 ("Contact Us", '<p>For privacy-related questions, please contact Vighnaharta Glass through the contact details provided on our <a href="contact.html">contact page</a>.</p>')],
                ["<p>Vighnaharta Glass respects the privacy of visitors and customers who interact with our website.</p>",
                 "<p>This Privacy Policy explains how we collect, use and protect the information shared through our website.</p>"])


def build_terms():
    build_legal("terms.html", "Terms & Conditions",
                "Terms & Conditions for using the Vighnaharta Glass website.",
                [("Website Information", "<p>The content provided on this website is intended for general information about our company, products and services.</p><p>We make reasonable efforts to maintain accurate information; however, product specifications, availability and service details may change.</p>"),
                 ("Product Information", "<p>Product images, descriptions, designs and specifications are provided for informational purposes. Actual products may vary depending on specifications, customisation and production requirements.</p>"),
                 ("Enquiries and Quotations", "<p>Submitting an enquiry through our website does not automatically constitute an order confirmation or contractual agreement.</p><p>All quotations, pricing, quantities, payment terms and delivery schedules will be communicated separately.</p>"),
                 ("Custom Orders", "<p>Customised manufacturing requirements will be evaluated based on product specifications, feasibility, order quantity and mutually agreed terms.</p>"),
                 ("Intellectual Property", "<p>Website content, branding, graphics, text and other materials may not be reproduced or used without appropriate permission.</p>"),
                 ("Third-Party Links", "<p>We are not responsible for the content, availability or policies of external websites linked from our website.</p>"),
                 ("Changes to Terms", "<p>Vighnaharta Glass reserves the right to update these Terms &amp; Conditions whenever necessary.</p>"),
                 ("Contact Information", '<p>For questions regarding these Terms &amp; Conditions, please contact our team through the website <a href="contact.html">contact page</a>.</p>')],
                ["<p>Welcome to the Vighnaharta Glass website. By accessing or using this website, you agree to the following Terms &amp; Conditions.</p>"])


def build_seo_files():
    pages = ["", "about.html", "products.html", "services.html", "blog.html", "contact.html"] + \
            [f"products/{p['slug']}.html" for p in PRODUCTS] + ["privacy-policy.html", "terms.html"]
    today = date.today().isoformat()
    urls = "".join(f"  <url><loc>{SITE_URL}/{u}</loc><lastmod>{today}</lastmod></url>\n" for u in pages)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")


if __name__ == "__main__":
    build_home()
    build_about()
    build_products()
    build_services()
    for prod in PRODUCTS:
        build_product_detail(prod)
    build_blog()
    build_contact()
    build_privacy()
    build_terms()
    build_seo_files()
    print(f"Built site into {OUT}")
