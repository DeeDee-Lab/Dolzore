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

    def test_closed_home_and_retained_music_assets(self):
        home=(DOCS/"index.html").read_text(encoding="utf-8")
        music=(DOCS/"music/index.html").read_text(encoding="utf-8")
        self.assertIn("DOLZORE — Closed",home)
        self.assertIn("この旧公開サイトは閉鎖されています。新しいUnity版は公開準備中です。",home)
        self.assertIn('name="robots" content="noindex,nofollow,',home)
        for marker in ("data-town-canvas","town-game.js","data-world-label-layer"):
            self.assertNotIn(marker,home)
        game=(DOCS/"town-game.js").read_text(encoding="utf-8")
        self.assertIn("dolzore-characters.png",game)
        for name in ("SORA","MELO","YUZU","PON"):
            self.assertIn(name,game)
        for location in ('id:"bar"','id:"journal"','id:"river"','id:"station"'):
            self.assertIn(location,game)
        self.assertIn("dolzore-first-town.png",game)
        self.assertIn("data-jukebox",music)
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

    def test_closed_legacy_indexing_policy_and_retained_journal_metadata(self):
        from html.parser import HTMLParser
        import xml.etree.ElementTree as ET

        class PageMetadata(HTMLParser):
            def __init__(self):
                super().__init__()
                self.robots=[]
                self.canonicals=[]
            def handle_starttag(self,tag,attrs):
                a=dict(attrs)
                if tag=="meta" and (a.get("name") or "").lower()=="robots":
                    self.robots.append({v.strip().lower() for v in (a.get("content") or "").split(",")})
                if tag=="link" and "canonical" in (a.get("rel") or "").lower().split():
                    self.canonicals.append(a.get("href"))

        home=(DOCS/"index.html").read_text(encoding="utf-8")
        metadata=PageMetadata()
        metadata.feed(home)
        self.assertEqual(len(metadata.robots),1)
        self.assertTrue({"noindex","nofollow","noarchive","nosnippet","noimageindex"} <= metadata.robots[0])
        self.assertFalse({"index","follow"} & metadata.robots[0])
        self.assertIn("DOLZORE — Closed",home)
        self.assertIn("この旧公開サイトは閉鎖されています。新しいUnity版は公開準備中です。",home)

        retained=(
            ("journal/index.html","https://deedee-lab.github.io/Dolzore/journal/"),
            ("journal/projector-150inch-4k-2026/index.html","https://deedee-lab.github.io/Dolzore/journal/projector-150inch-4k-2026/"),
        )
        for path,canonical in retained:
            metadata=PageMetadata()
            metadata.feed((DOCS/path).read_text(encoding="utf-8"))
            self.assertEqual(len(metadata.robots),1,path)
            self.assertTrue({"index","follow"} <= metadata.robots[0],path)
            self.assertFalse({"noindex","nofollow"} & metadata.robots[0],path)
            self.assertEqual(metadata.canonicals,[canonical],path)

        robots=(DOCS/"robots.txt").read_text(encoding="utf-8")
        directives=[line.split("#",1)[0].strip().lower() for line in robots.splitlines()]
        self.assertEqual([line for line in directives if line],["user-agent: *","disallow: /"])

        sitemap=ET.parse(DOCS/"sitemap.xml").getroot()
        self.assertEqual(sitemap.tag,"{http://www.sitemaps.org/schemas/sitemap/0.9}urlset")
        self.assertEqual(len(sitemap),0)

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
        import math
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
        expected=[
            "BenQ TK700STi","BenQ TK705STi","BenQ TK710STi","Optoma UHD35STx",
            "ViewSonic X10-4K","XGIMI AURA","XGIMI HORIZON S Max","JMGO N1S Ultra 4K",
            "Epson EH-LS800","BenQ X3100i","NOMVDIC P1000","BenQ X500i",
            "Optoma GT2160HDR","BenQ W2720i",
        ]
        for key in ("modelSummaries","targets","trackedModels"):
            self.assertIsInstance(snapshot.get(key),list,key)
            self.assertEqual(len(snapshot[key]),14,key)
        tracked=snapshot["trackedModels"]
        self.assertEqual(len(set(tracked)),14)
        self.assertEqual(set(tracked),set(expected))
        for key in ("targets","modelSummaries"):
            for row in snapshot[key]:
                self.assertIsInstance(row,dict,key)
                self.assertIn("model",row,key)
            self.assertEqual([row["model"] for row in snapshot[key]],tracked,key)

        with_threshold=[]
        for target,summary in zip(snapshot["targets"],snapshot["modelSummaries"]):
            model=target["model"]
            for key in ("strongBuy","consider"):
                self.assertIn(key,target,model)
                self.assertIn(key,summary,model)
                self.assertEqual(target[key],summary[key],model)
                for value in (target[key],summary[key]):
                    if value is not None:
                        self.assertTrue(type(value) in (int,float) and math.isfinite(value) and value>0,model)
            strong,consider=target["strongBuy"],target["consider"]
            if strong is not None and consider is not None:
                self.assertLessEqual(strong,consider,model)
                with_threshold.append(target)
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

    def test_closed_legacy_sitemap_is_empty(self):
        import xml.etree.ElementTree as ET
        sitemap=(DOCS/"sitemap.xml").read_text(encoding="utf-8")
        for blocked in ("business","apps","buying-guide","smartbuy","qa","about"):
            self.assertNotIn(blocked,sitemap.lower())
        root=ET.fromstring(sitemap)
        ns="{http://www.sitemaps.org/schemas/sitemap/0.9}"
        self.assertEqual(root.tag,ns+"urlset")
        self.assertEqual(len(root),0)
        self.assertEqual(len(root.findall(".//"+ns+"url")),0)
        self.assertEqual(len(root.findall(".//"+ns+"loc")),0)
        self.assertFalse((root.text or "").strip())

if __name__=="__main__":
    unittest.main()
