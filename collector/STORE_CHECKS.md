**Initial research only, before the trial in section 10**

No store has given permission. No product data has been collected.

# Discount Check — Phase 1, Step 1
## Candidate store research

**Date checked: 24 December 2026**

I investigated five Pakistani online stores using only home pages, robots.txt and terms pages. I did not visit individual product or category pages or collect product data.

## 1. Summary

| Store | Shoes | Clothes | Home / personal care | Verdict |
|---|---|---|---|---|
| Al-Fatah | ✅ | ✅ | ✅ | 🟡 UNCLEAR |
| Daraz | — | ✅ | ✅ | 🔴 FORBIDDEN |
| Limelight | ✅ | ✅ | ✅ Fragrances | 🟡 UNCLEAR |
| Naheed | — | — | ✅ | 🟡 UNCLEAR |
| Bagallery | — | — | — | 🟡 UNCLEAR |

**✅** Confirmed from the visible homepage menu or category section.

**—** Not confirmed. This does not mean the store does not sell that category.

### Understanding the verdicts

- 🟢 **ALLOWED:** Clear permission for the intended automated collection.
- 🔴 **FORBIDDEN:** Explicit restrictions against the intended collection.
- 🟡 **UNCLEAR:** Missing information, insufficient permission or unclear restrictions.

---

## 2. Al-Fatah

**Website:** [alfatah.pk](https://alfatah.pk/)

**Date checked:** 24 December 2026

### Categories confirmed

| Category | Homepage menu evidence |
|---|---|
| Shoes | Shoes |
| Clothes | Mens Jacket, Mens Upper & Hoodies |
| Home / personal care | Personal Care & Beauty Products |

[Source — Al-Fatah homepage](https://alfatah.pk/)

### Robots.txt

[Open robots.txt](https://alfatah.pk/robots.txt)

Relevant lines:

```text
# Shopify storefront. Public product, collection, page, blog, policy, cart, and localized HTML is crawlable.
User-agent: *
Disallow: /recommendations/products
Disallow: /collections/*sort_by*
Disallow: /collections/*filter*&*filter*
```

**Simple explanation:**

- Ordinary public product pages are described as crawlable.
- Ordinary category pages are described as crawlable.
- Certain sorting and filtering URLs are restricted.
- Product recommendation endpoints are restricted.

### Terms and conditions

[Read Al-Fatah's terms](https://alfatah.pk/pages/terms-conditions)

Relevant quote:

> “The intellectual property and software on the Al-Fatah site(s) may be used only as a shopping resource.”

The terms also restrict material to personal, non-commercial use. I did not find explicit permission for automated price collection.

The shopping-only restriction creates an additional concern for a research project.

**Verdict: 🟡 UNCLEAR**

The robots.txt file permits ordinary crawling, but the terms do not clearly authorize your intended research.

---

## 3. Daraz Pakistan

**Website:** [www.daraz.pk](https://www.daraz.pk/)

**Date checked:** 24 December 2026

### Categories confirmed

| Category | Homepage evidence |
|---|---|
| Shoes | Not confirmed from the visible category section |
| Clothes | Hoodies & Sweatshirts |
| Home / personal care | Face Mask & Packs |

[Source — Daraz homepage](https://www.daraz.pk/)

### Robots.txt

[Open robots.txt](https://www.daraz.pk/robots.txt)

Relevant lines:

```text
User-agent: *
Disallow: /catalog/
Disallow: /shop/*.htm
Disallow: /*from=
```

**Simple explanation:**

- URLs under `/catalog/` are restricted.
- Certain shop pages are restricted.
- Some URLs containing tracking parameters are restricted.
- I found no blanket product-page restriction in the retrieved file.

### Terms and conditions

[Read Daraz's terms](https://pages.daraz.pk/wow/gcp/route/daraz/pk/upr/router?at_iframe=1&data_prefetch=true&hybrid=1&prefetch_replace=1&wh_pid=/lazada/channel/pk/terms-and-condition/user-terms-and-conditions)

Daraz explicitly excludes:

> “any collection and use of any product listings, descriptions, or prices”

It also excludes:

> “any use of data mining, robots, or similar data gathering and extraction tools.”

These restrictions directly cover your planned price collector.

**Verdict: 🔴 FORBIDDEN**

Automated price collection is explicitly restricted under the published terms.

---

## 4. Limelight

**Website:** [www.limelight.pk](https://www.limelight.pk/)

**Date checked:** 24 December 2026

### Categories confirmed

| Category | Homepage menu evidence |
|---|---|
| Shoes | Footwear |
| Clothes | Unstitched, Dresses, Pants, Jeans |
| Home / personal care | Fragrances |

[Source — Limelight homepage](https://www.limelight.pk/)

Fragrances could fit your personal care category. A wider range of home or personal care items was not confirmed.

### Robots.txt

[Open robots.txt](https://www.limelight.pk/robots.txt)

Relevant directives, separated into lines for readability:

```text
User-agent: *
Disallow: /collections/*sort_by*
Disallow: /collections/*+*
Disallow: */collections/*filter*&*filter*
Disallow: /search
Disallow: /recommendations/products
```

**Simple explanation:**

- No general restriction on ordinary product pages was visible.
- Certain filtered and sorted category pages are restricted.
- Search and recommendation endpoints are restricted.

**Important limitation:** The available robots.txt copy was reported as approximately 1.6 years old. Its current rules remain unverified.

### Terms and conditions

[Attempted terms page](https://www.limelight.pk/pages/terms-and-conditions)

**Not checked.** The page was inaccessible through the research tool.

No terms quote is available.

**Verdict: 🟡 UNCLEAR**

The current robots.txt rules and permission for automated access remain unconfirmed.

---

## 5. Naheed

**Website:** [www.naheed.pk](https://www.naheed.pk/)

**Date checked:** 24 December 2026

### Categories confirmed

| Category | Homepage menu evidence |
|---|---|
| Shoes | Not confirmed |
| Clothes | Not confirmed |
| Home / personal care | Hair Care, Fragrances |

[Source — Naheed homepage](https://www.naheed.pk/)

The menu also showed Shoe Care. I did not count shoe-care products as shoes.

### Robots.txt

[Attempted robots.txt](https://www.naheed.pk/robots.txt)

**Not checked.**

The research tool returned:

```text
URL https://www.naheed.pk/robots.txt is not accessible via this tool.
```

I stopped further investigation of this store.

### Terms and conditions

**Not checked.**

**Verdict: 🟡 UNCLEAR**

There is insufficient evidence to establish permission.

---

## 6. Bagallery

**Website:** [www.bagallery.com](https://www.bagallery.com/)

**Date checked:** 24 December 2026

### Categories

| Category | Result |
|---|---|
| Shoes | Not checked |
| Clothes | Not checked |
| Home / personal care | Not checked |

### Homepage

The research tool returned:

```text
URL https://www.bagallery.com/ is not accessible via this tool.
```

I stopped further investigation of this store.

### Robots.txt

**Not checked.**

### Terms and conditions

**Not checked.**

**Verdict: 🟡 UNCLEAR**

The website could not be inspected. I cannot establish its rules or category coverage.

---

## 7. Final comparison

| Store | Homepage | Robots.txt | Terms | Explicit scraping permission |
|---|---|---|---|---|
| Al-Fatah | ✅ | ✅ | ✅ | Unclear |
| Daraz | ✅ | ✅ | ✅ | Forbidden |
| Limelight | ✅ | ⚠️ Old copy | Not checked | Unclear |
| Naheed | ✅ | Not checked | Not checked | Unclear |
| Bagallery | Not checked | Not checked | Not checked | Unclear |

### Research results

| Verdict | Number of stores |
|---|---:|
| 🟢 ALLOWED | 0 |
| 🔴 FORBIDDEN | 1 |
| 🟡 UNCLEAR | 4 |
| **Total investigated** | **5** |

**None of the five stores has been confirmed as allowing your planned automated price collection.**

A robots.txt file allowing access does not automatically grant permission under a store's terms.

## 8. End report

### A. What I opened successfully

- Four home pages.
- Three robots.txt files, including one outdated copy.
- Two terms and conditions pages.

### B. What failed

- Bagallery homepage.
- Naheed robots.txt.
- Limelight terms page.

The research tool reported access errors. I cannot confirm whether these were deliberate store blocks or technical limitations.

### C. What was not checked

- Individual product pages.
- Individual category pages.
- Product prices or availability.
- Product quantities in each category.
- Whether prices require JavaScript.
- Naheed and Bagallery terms.
- Bagallery robots.txt.
- Written permission from any store.

No code was written, no project files were changed, no access restrictions were bypassed and no product data was collected.

**No store has been selected. The decision remains yours.**

## 9. Trial request — 24 December 2026

The owner described permission for daraz.com as UNCLEAR and chose to request a trial of 100 shoe listings, starting with five. This records the owner's decision. No store permission was provided.

- [daraz.com robots.txt](https://daraz.com/robots.txt) returned HTTP 404 Not Found. No rules were available there to check the shoe category or product pages. A missing file does not establish a ban or give permission.
- The earlier FORBIDDEN verdict applies to www.daraz.pk. Its terms exclude collecting prices and using robots. The two domains were not treated as interchangeable.
- The trial stopped at step 1. No category or product page was opened. No category link, sizes, listings or prices were recorded.

## 10. Al-Fatah shoe trial — 2026-12-24 (Karachi)

The owner chose a five-shoe trial knowing that permission is UNCLEAR.
This is the owner's decision. The store has not given separate permission.
The opening statement about no data describes the earlier research phase.

[robots.txt](https://alfatah.pk/robots.txt) returned HTTP 200. The general
group has `Allow: /` and describes public product and collection HTML as
crawlable. I used no sorting or filtering parameters.

The [Shoes menu](https://alfatah.pk/collections/online-shoes-in-pakistan)
led to the default collection. The initial grid was empty. I used the order
of product handles in the unfiltered collection HTML. The order in a
rendered browser was not independently checked.

Selection rule: skip duplicates, unavailable shoes and unconfirmed sizes.
Use the first available named size per shoe. The first product, EXCELLENT
MEN SHOES IR 02, had only "Default Title" and was skipped. The next five
were SH001 through SH005, with sizes 41, M, S, 8 and 8 respectively.

The trial saved five rows with status `ok` to `data/raw/2026-12-24.csv`.
Seller was left blank because the page label identified a brand.

The owner checked SH001 through SH005 in a browser. All five names,
sizes, sale prices and crossed-out prices matched the trial records.
