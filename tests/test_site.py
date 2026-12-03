from __future__ import annotations
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/"docs"

class MusicOnlySiteTests(unittest.TestCase):
    def test_track_catalog_is_exactly_60_and_music_only(self):
        data=json.loads((DOCS/"data/tracks.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["tracks"]),60)
        self.assertEqual(data["policy"]["saleScope"],"music-only")
        self.assertTrue(data["policy"]["sampleOnlyPublic"])
        self.assertFalse(data["policy"]["fullAudioPublic"])
        ids=[x["id"] for x in data["tracks"]]
        self.assertEqual(ids[0],"BGM-001")
        self.assertEqual(ids[-1],"BGM-060")
        self.assertEqual(len(set(ids)),60)

    def test_every_track_has_exact_purchase_and_sample_contract(self):
        data=json.loads((DOCS/"data/tracks.json").read_text(encoding="utf-8"))
        purchase_urls=[]
        ready=0
        for t in data["tracks"]:
            self.assertTrue(t["purchaseUrl"].startswith("https://buy.stripe.com/"))
            purchase_urls.append(t["purchaseUrl"])
            self.assertEqual(t["priceYen"],200)
            self.assertEqual(t["sampleSeconds"],20)
            self.assertRegex(t["sampleFile"],r"^bgm-\d{3}\.mp3$")
            if t.get("previewReady"):
                ready += 1
                self.assertTrue(str(t.get("previewUrl","")).startswith("https://"))
            else:
                self.assertFalse(t.get("previewUrl"))
        self.assertEqual(len(set(purchase_urls)),60)
        self.assertGreaterEqual(ready,6)

    def test_public_track_titles_and_descriptions_are_selection_friendly(self):
        data=json.loads((DOCS/"data/tracks.json").read_text(encoding="utf-8"))
        for t in data["tracks"]:
            title=t["title"]
            self.assertNotRegex(title,r"(?i)(?:\bv\d+\b|version\s*\d+)")
            self.assertTrue(t.get("sceneEn"),t["id"])
            self.assertTrue(t.get("sceneJa"),t["id"])
            self.assertTrue(t.get("descriptionJa"),t["id"])
            self.assertNotIn("・",t["sceneEn"])
        self.assertEqual(next(t for t in data["tracks"] if t["id"]=="BGM-002")["title"],"Sunny Everyday")

    def test_music_positioning_is_for_video_creators(self):
        music=(DOCS/"music/index.html").read_text(encoding="utf-8")
        self.assertIn("動画制作向けBGM",music)
        self.assertIn("YouTube",music)
        self.assertIn("TikTok",music)
        self.assertIn("Reels",music)
        self.assertIn("商用・収益化動画",music)
        self.assertNotIn("音楽屋",music)
        self.assertNotIn("MUSIC SHOP",music)

    def test_public_pages_are_github_native_and_do_not_reference_full_audio_source(self):
        for p in DOCS.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in {".html",".js",".css",".json",".xml",".txt"}:
                continue
            text=p.read_text(encoding="utf-8",errors="ignore")
            self.assertNotIn("downloads"+"/"+"bgm",text,p)
            self.assertNotIn("dolzore"+"."+"lovable"+".app",text,p)

    def test_home_and_music_surface_are_music_only(self):
        home=(DOCS/"index.html").read_text(encoding="utf-8")
        music=(DOCS/"music/index.html").read_text(encoding="utf-8")
        self.assertIn("data-jukebox",music)
        self.assertIn("data-town-canvas",home)
        game=(DOCS/"town-game.js").read_text(encoding="utf-8")
        self.assertIn("dolzore-characters.png",game)
        for name in ("SORA","MELO","YUZU","PON"):
            self.assertIn(name,home+game)
        self.assertIn("town-game.js",home)
        self.assertIn("data-world-label-layer",home)
        self.assertIn('id:"bar"',game)
        self.assertIn('id:"journal"',game)
        self.assertIn('id:"river"',game)
        self.assertIn('id:"station"',game)
        self.assertIn("dolzore-first-town.png",game)
        self.assertIn("dolzore-jukebox.png",music)
        self.assertNotIn("dolzore-town.svg",home)
        self.assertNotIn("dolzore-jukebox.svg",music)
        self.assertNotIn("Business",home)
        self.assertNotIn("Buying Guide",home)
        self.assertNotIn("SmartBuy",home)


    def test_about_and_old_business_brand_story_are_not_public_navigation(self):
        forbidden_copy="繰り返し作業を減らし、つくる時間を増やす"
        findings=[]
        for p in DOCS.rglob("*.html"):
            text=p.read_text(encoding="utf-8",errors="ignore")
            rel=str(p.relative_to(DOCS))
            if p != DOCS/"about/index.html":
                if ">ABOUT<" in text or "/about/" in text or 'href="about/"' in text:
                    findings.append((rel,"ABOUT navigation"))
            if forbidden_copy in text:
                findings.append((rel,"obsolete business-brand story"))
        self.assertEqual(findings,[],f"obsolete ABOUT/business copy remains: {findings}")

        about=(DOCS/"about/index.html").read_text(encoding="utf-8")
        self.assertIn('http-equiv="refresh"',about)
        self.assertNotIn("Creator BGMだけです",about)
        self.assertNotIn("アプリやその他の商品",about)

    def test_support_and_legal_surfaces_are_github_native(self):
        support=(DOCS/"support/index.html").read_text(encoding="utf-8")
        legal=(DOCS/"legal/index.html").read_text(encoding="utf-8")
        self.assertIn("Creator BGM",support)
        self.assertIn("instagram.com/dolzoreofficial",support)
        for route in ("privacy","terms","refund","tokusho","disclosure"):
            self.assertIn(f"../{route}/",legal)
            self.assertTrue((DOCS/route/"index.html").exists(),route)
        for p in (DOCS/"legal/index.html", DOCS/"privacy/index.html", DOCS/"terms/index.html", DOCS/"refund/index.html", DOCS/"tokusho/index.html", DOCS/"disclosure/index.html"):
            text=p.read_text(encoding="utf-8",errors="ignore")
            self.assertNotIn("dolzore.lovable.app",text,p)
            self.assertNotIn("Business Packs",text,p)
            self.assertNotIn("SmartBuy",text,p)
            self.assertNotIn("AI検収",text,p)

    def test_music_only_legal_truth(self):
        terms=(DOCS/"terms/index.html").read_text(encoding="utf-8")
        refund=(DOCS/"refund/index.html").read_text(encoding="utf-8")
        tokusho=(DOCS/"tokusho/index.html").read_text(encoding="utf-8")
        disclosure=(DOCS/"disclosure/index.html").read_text(encoding="utf-8")
        self.assertIn("現在一般販売している商品は、DOLZORE Creator BGM",terms)
        self.assertIn("DOLZORE Creator BGM",refund)
        self.assertIn("1曲 200円",tokusho)
        self.assertIn("現在の一般販売",disclosure)


    def test_all_public_html_excludes_stopped_sales_navigation(self):
        blocked=("Buying Guide","Business Packs","/business","/apps","QA-001","QA-002","QA-003","QA-004")
        findings=[]
        for p in DOCS.rglob("*.html"):
            text=p.read_text(encoding="utf-8",errors="ignore")
            rel=p.relative_to(DOCS)
            for marker in blocked:
                if marker.lower() in text.lower():
                    findings.append((str(rel),marker))
            # SmartBuy is allowed only as editorial market information inside Journal.
            if "smartbuy" in text.lower() and "journal" not in rel.parts:
                findings.append((str(rel),"SmartBuy outside Journal"))
        self.assertEqual(findings,[],f"stopped public sales surface remains: {findings}")

    def test_projector_journal_is_editorial_not_sales(self):
        article=DOCS/"journal/projector-150inch-4k-2026/index.html"
        self.assertTrue(article.exists())
        text=article.read_text(encoding="utf-8")
        self.assertIn("150インチで後悔しない4Kプロジェクター10選",text)
        self.assertIn("実機レビューではありません",text)
        self.assertIn("data-smartbuy-market",text)
        self.assertNotIn("buy.stripe.com",text)
        self.assertNotIn("購入する",text)
        self.assertNotIn("カートに入れる",text)

        articles=json.loads((DOCS/"data/articles.json").read_text(encoding="utf-8"))
        self.assertEqual(len(articles["articles"]),1)
        self.assertEqual(articles["articles"][0]["url"],"projector-150inch-4k-2026/")

        snapshot=json.loads((DOCS/"data/smartbuy-projectors.json").read_text(encoding="utf-8"))
        self.assertIn("used",snapshot)
        self.assertIn("newItems",snapshot)

    def test_approved_search_pages_are_indexable(self):
        approved=(
            DOCS/"index.html",
            DOCS/"journal/index.html",
            DOCS/"journal/projector-150inch-4k-2026/index.html",
        )
        for p in approved:
            text=p.read_text(encoding="utf-8").lower()
            self.assertNotIn('name="robots" content="noindex',text,p)
            self.assertIn('name="robots" content="index,follow',text,p)
            self.assertIn('rel="canonical"',text,p)

        robots=(DOCS/"robots.txt").read_text(encoding="utf-8")
        self.assertIn("Allow: /",robots)
        self.assertNotIn("Disallow: /",robots)
        self.assertIn("https://deedee-lab.github.io/Dolzore/sitemap.xml",robots)

        sitemap=(DOCS/"sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("/journal/projector-150inch-4k-2026/",sitemap)

    def test_electronics_journal_decision_ui_contract(self):
        journal=(DOCS/"journal/index.html").read_text(encoding="utf-8")
        article=(DOCS/"journal/projector-150inch-4k-2026/index.html").read_text(encoding="utf-8")
        self.assertIn("TOOLS DISTRICT",journal)
        self.assertIn("PROJECTOR",journal)
        self.assertIn("AUDIO",journal)
        self.assertIn("projector-150inch-4k-2026/",journal)

        self.assertEqual(article.count('data-product-card'),10)
        self.assertIn("data-projector-filters",article)
        self.assertIn("data-throw-tool",article)
        self.assertIn("data-market-targets",article)
        self.assertIn("買い目安・市場を見る",article)
        self.assertIn("メルカリ検索",article)
        self.assertNotIn("buy.stripe.com",article)

        snapshot=json.loads((DOCS/"data/smartbuy-projectors.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(snapshot.get("targets",[])),6)
        self.assertIn("used",snapshot)
        self.assertIn("newItems",snapshot)

        media=json.loads((DOCS/"data/product-media.json").read_text(encoding="utf-8"))
        self.assertEqual(len(media.get("products",[])),10)
        for row in media["products"]:
            self.assertTrue(str(row.get("sourceUrl","")).startswith("https://"))
            image=row.get("imageUrl")
            if image:
                self.assertTrue(str(image).startswith("https://"))

    def test_smartbuy_instant_price_decision_contract(self):
        article=(DOCS/"journal/projector-150inch-4k-2026/index.html").read_text(encoding="utf-8")
        script=(DOCS/"site.js").read_text(encoding="utf-8")
        snapshot=json.loads((DOCS/"data/smartbuy-projectors.json").read_text(encoding="utf-8"))

        self.assertIn("data-market-decision",article)
        self.assertIn("監視中モデルの現在地",article)
        self.assertIn("今買ってよい中古",article)

        self.assertIn("現在確認価格",script)
        self.assertIn("高いので待ち",script)
        self.assertIn("updateProductCards",script)
        self.assertIn("observedUsed",script)
        self.assertIn("modelSummaries",script)

        self.assertGreaterEqual(snapshot.get("schemaVersion",0),3)
        self.assertIn("observedUsed",snapshot)
        self.assertEqual(len(snapshot.get("modelSummaries",[])),10)
        self.assertEqual(len(snapshot.get("targets",[])),10)
        self.assertEqual(len(snapshot.get("trackedModels",[])),10)

        with_threshold=[x for x in snapshot["targets"] if x.get("strongBuy") is not None and x.get("consider") is not None]
        self.assertGreaterEqual(len(with_threshold),6)

    def test_product_media_manifest_has_real_photos(self):
        media=json.loads((DOCS/"data/product-media.json").read_text(encoding="utf-8"))
        products=media.get("products",[])
        self.assertEqual(len(products),10)
        resolved=[x for x in products if x.get("imageUrl")]
        self.assertGreaterEqual(len(resolved),8)
        for row in resolved:
            self.assertTrue(str(row["imageUrl"]).startswith("https://"))
            self.assertTrue(str(row["sourceUrl"]).startswith("https://"))

    def test_sitemap_excludes_stopped_non_music_lanes(self):
        sitemap=(DOCS/"sitemap.xml").read_text(encoding="utf-8")
        for blocked in ("business","apps","buying-guide","smartbuy","qa","about"):
            self.assertNotIn(blocked,sitemap.lower())
        for required in ("/music/","/journal/","/support/","/legal/","/privacy/","/terms/","/refund/","/tokusho/","/disclosure/"):
            self.assertIn(required,sitemap)


    def test_english_listing_copy_matches_r24_snapshot_for_all_60_tracks(self):
        data=json.loads((DOCS/"data/tracks.json").read_text(encoding="utf-8"))
        reference=json.loads((ROOT/"tests/fixtures/r24_english_copy_reference.json").read_text(encoding="utf-8"))
        records=reference["records"]
        expected={row["id"]:row for row in records}
        self.assertEqual(len(records),60)
        self.assertEqual(len(expected),60)
        self.assertEqual({x["id"] for x in data["tracks"]},set(expected))
        for track in data["tracks"]:
            source=expected[track["id"]]
            self.assertEqual(track.get("descriptionEn"),source["descriptionEn"],track["id"])
            self.assertEqual(track.get("tagsEn"),source["tagsEn"],track["id"])
            self.assertEqual(track.get("videoScenesEn"),source["videoScenesEn"],track["id"])
            self.assertEqual(len(track["tagsEn"]),5,track["id"])
            self.assertEqual(len(track["videoScenesEn"]),3,track["id"])

    def test_jukebox_bilingual_copy_toggle_and_cross_language_search(self):
        music=(DOCS/"music/index.html").read_text(encoding="utf-8")
        script=(DOCS/"site.js").read_text(encoding="utf-8")
        self.assertIn('data-track-language',music)
        self.assertIn('<option value="ja" selected>日本語</option>',music)
        self.assertIn('<option value="en">English</option>',music)
        self.assertIn("function copyFor(track)",script)
        self.assertIn("track.descriptionEn",script)
        self.assertIn("track.descriptionJa",script)
        self.assertIn("track.tagsEn",script)
        self.assertIn("track.videoScenesEn",script)
        self.assertIn('languageSelect.addEventListener("change"',script)
        self.assertIn("track.sceneJa",script)
        self.assertIn("purchase.href=track.purchaseUrl",script)


if __name__=="__main__":
    unittest.main()
