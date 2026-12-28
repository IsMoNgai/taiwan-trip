---
name: trip-site
description: Interview someone about their trip, then build them a one-page trip website from the answers (day plans, draggable maps, stop photos, costs, offline maps, friends' votes through a Google Form), using this repo's Taiwan site as the template. Use when someone wants a trip site like this one, with or without a finished itinerary.
---

# 用這個網站做範本，重建一個新行程的網站

範本是 repo 根目錄的 `index.html`（[網站](https://ismongai.github.io/taiwan-trip/)）：一個純靜態網頁，沒有框架，不用編譯，GitHub Pages 直接就能放。做法是**複製它，換掉資料，保留程式**。不要從零重寫。

整個流程：**問問題 → 給主人看文字版行程 → 主人說好 → 做網站 → 檢查 → 發布**。主人只需要回答問題和做第 6、8 節寫明的幾個步驟，不用懂程式。

這個資料夾裡有：

| 檔案 | 用途 |
|---|---|
| `scripts/maps.py` | 由 `trip.json` 產生底圖、開車路線、頁首的總圖、步行小地圖 |
| `scripts/stops.py` | 在 Wikimedia Commons 找可重用的相片，產生景點下面的「相片、步行地圖」區塊 |
| `scripts/offline.js` | 由做好的網站截圖，產生離線地圖 PDF 和 JPG |
| `scripts/check.js` | 用真的瀏覽器檢查成品 |
| `google-form.gs` | 朋友提交選擇用的 Google 表格和統計（Google Apps Script） |

## 0. 三條規則

1. **網站是公開的。**住宿名稱和地址、航班、訂單編號、租車公司和取車地點、電話、全名、護照資料，一律不寫。住宿只寫城市，路線的起點和終點用市中心或車站，不要用住宿座標。先問主人哪些名字和相片可以公開。
2. **不要沿用這次行程的個人資料。**`photo-1.jpg` 至 `photo-4.jpg`（旅伴照片）、六個名字、收件電郵、`FORM` 裡的連結、費用、`cyrus` 和 `cars` 區塊都屬於台灣這次行程。新行程要全部換掉或刪掉。如果把新行程的選擇送到舊的 `FORM`，會弄亂別人的統計。
3. **沒查過的事不要寫成事實。**營業時間、門票、日落、封路、末班車要上網查，並對照到達時間。估計就寫「估計」。私人資料一旦推上公開 repo，就會留在歷史裡，所以推之前要先檢查。

## 1. 先問問題

一開始就問，不要先動手做，也不要叫主人自己填表或改檔案。

**怎樣問**

- 用主人的語言。先用一句話說明會做出甚麼，附上[範本網站](https://ismongai.github.io/taiwan-trip/)，再開始問。
- 分三輪，每輪一則訊息，題目編號，每題附例子或選項。你的工具有選項式提問的話就用它。等主人答完一輪，才問下一輪。
- 主人已經說過的、貼過的行程或文件裡有的，不要再問，直接覆述讓主人更正。
- 每一輪都說明：「不知道」、「你決定」和跳過都可以。這些題目用下面的預設，之後告訴主人你選了甚麼。
- 答案有矛盾或太趕（例如一天開車 9 小時），當場指出，給兩個選擇。
- 不要索取訂單編號、護照、住宿地址。主人自己貼了，也只用來排行程，不寫進網站。

**第一輪：行程（沒有這些就做不到）**

1. 去哪裡？哪天出發，哪天回來？抵達和離開大約幾點、在哪個機場或車站？
2. 幾個人？有沒有小孩、長輩，或走不了太多路的人？
3. 怎樣移動：自駕、火車、包車，還是混合？自駕的話，幾輛車、幾個人可以開？
4. 已經有行程嗎？有就整份貼上來。沒有的話，有沒有一定要去的地方，或一定不去的？
5. 每晚住哪個城市？未訂的話，要不要由我建議？（只要城市，不用酒店名稱）

**第二輪：喜好**

6. 最早幾點可以起床？想排得滿，還是輕鬆？
7. 喜歡甚麼：自然、美食、歷史、購物、夜市、主題樂園、看日落？
8. 有沒有哪一天想要兩三條路線，或者有甚麼額外活動，讓大家投票選？
9. 預算大約多少？用甚麼貨幣顯示，要不要換算成另一種貨幣？
10. 有沒有不能改的時間，例如已訂的門票、餐廳、表演？

**第三輪：網站**

11. 網站用甚麼語言？標題寫甚麼？
12. 網站是公開的，有連結的人都看得到。可以放朋友的名字或相片嗎？哪些？
13. 要不要讓朋友投票選景點？要的話，名單怎樣寫（建議用暱稱），用誰的 Google 帳戶收集？後備收件電郵可以公開嗎？
14. 要不要這些部分：費用、要帶多少現金、行李清單、車和行李、當地駕駛規則、離線地圖？
15. 有沒有 GitHub 帳戶？沒有的話，我會教你開。

**沒有回答時的預設**

| 項目 | 預設 |
|---|---|
| 起床、節奏 | 9:00 後起床，每天 3 至 5 個景點，每天開車不超過 5 小時 |
| 未訂的住宿 | 選當天最後一站附近、交通方便的城市 |
| 候選路線 | 沒有 |
| 貨幣 | 只用當地貨幣，不換算 |
| 語言 | 主人和你對話用的語言 |
| 名字、相片、電郵 | 不公開 |
| 投票 | 不要（投票需要名單和主人的 Google 帳戶） |
| 其他部分 | 費用、行李清單、離線地圖；自駕再加駕駛規則 |

目的地、日期、人數和移動方式沒有預設，一定要有答案。

把答案存在專案外面的 `../answers.md`，中途停了可以接着做。

**動手前先給主人看文字版**

排每天行程時倒推：先定不能改的時間（日落、關門、船班），再定出發和起床時間。上網查營業時間和休息日。車程先估計，做完第 3 節再用 `maps.py` 印出來的分鐘數核對，山路和長途另加兩至三成，每兩小時留一次休息。

然後給主人一份短的文字版，每天三行以內：

```
3/1（日）福岡 → 別府　9:00 起床，開車約 2.5 小時
11:00 太宰府天滿宮，13:00 午餐，16:30 別府地獄
住：別府
```

下面列出：你代主人選了甚麼、哪些是估計、會有哪些部分、會公開甚麼名字和相片。問主人一次：「這樣可以嗎？想改哪裡？」主人說好才開始做，因為之後改行程就要重做地圖和相片。

**答案用在哪裡**

| 答案 | 用在 |
|---|---|
| 1、3、4、5、8、10 | `trip.json`（第 2 節）、每天的 `<section>`（第 5 節） |
| 2、6、7 | 排行程和每個景點停多久 |
| 9 | 費用、`RATE` 和 `.cur`（第 5 節第 5、6 項） |
| 11 | 所有文字。改語言時，`text()` 裡的 `【想去】`、`【不想去】` 不要翻譯，統計腳本靠它們讀票 |
| 12 | 相片、名單、`../private.txt`（第 8 節） |
| 13 | 第 6 節 |
| 14 | 下半部的 `<section>`（第 5 節第 5 項）、第 7 節 |
| 15 | 第 8 節 |

## 2. 建立新專案

```bash
git clone https://github.com/IsMoNgai/taiwan-trip   # 還沒有這個 repo 的話
cp -r taiwan-trip new-trip && cd new-trip && rm -rf .git
rm -f photo-*.jpg s-*.jpg offline-*.jpg *.pdf base-map.json walks.json
pip install overturemaps shapely pillow
```

保留 `index.html`、`leaflet.js`、`leaflet.css`、`.nojekyll`、`say.mp3`（不想去的音效，可換可刪）和 `skills/`。

`README.md` 要重寫。

腳本會連到這些網址，網絡有限制時先請主人允許：`router.project-osrm.org`、`routing.openstreetmap.de`、`overturemaps-us-west-2.s3.amazonaws.com`、`commons.wikimedia.org`、`thumb.wikimedia.org`、`upload.wikimedia.org`。測試表格時還要 `script.google.com`、`script.googleusercontent.com`、`docs.google.com`。

在專案外面建立 `trip.json`，它不用公開：

```json
{
  "country": "JP",
  "bbox": [129.3, 31.0, 132.2, 34.1],
  "languages": ["zh-Hant", "ja"],
  "area": "county", "group": "region",
  "maps": [
    {"title": "福岡→別府", "points": [
      {"name": "福岡機場", "lat": 33.585, "lon": 130.451},
      {"name": "太宰府", "lat": 33.5196, "lon": 130.5349},
      {"name": "別府", "lat": 33.2796, "lon": 131.5008}]}
  ],
  "overview_maps": [0],
  "overview": [{"name": "別府", "date": "3/1", "lat": 33.2796, "lon": 131.5008}],
  "walks": {"dazaifu": [
    {"name": "太宰府站", "lat": 33.5193, "lon": 130.5312},
    {"name": "天滿宮", "lat": 33.5214, "lon": 130.5349}]},
  "photos": {"dazaifu": {"file": "File:在 Commons 找到的檔名.jpg", "alt": "太宰府天滿宮本殿"}},
  "blocks": [{"stop": "太宰府天滿宮", "title": "", "photos": ["dazaifu"], "walk": "dazaifu", "note": "沿參道走到本殿"}]
}
```

- `maps` 的次序就是地圖編號：第 0 張畫在 `id="m0"`。同一天有幾條候選路線時，**候選路線必須排在最前面**，因為分頁按鈕第 1 個對應 `m0`、`r0`，如此類推。第二個有候選路線的日子不受這個次序限制，見第 3 項「有候選路線的那天」。
- `points` 沒有 `name` 的點只用來拉住路線，不會顯示。
- `area`、`group` 是 Overture 的行政區級別：`region`、`county`、`locality`。`bbox` 只包行程範圍，加約 0.3 度邊。底圖超過 1 MB 就縮小範圍或改用較大的行政區。

## 3. 地圖

```bash
python3 skills/trip-site/scripts/maps.py ../trip.json ../made
cp ../made/base-map.json ../made/walks.json .
```

| 產物 | 放到哪裡 |
|---|---|
| `mr.js` | 取代 `index.html` 裡 `const MR=[...]` 那一行 |
| `overview.js` 的 `land path d` | 取代 `$('map').innerHTML` 裡第一個 `<path d="…"` 的內容 |
| `overview.js` 的 `route`、`stops` | 取代 `const route`、`const stops`。每個 stop 是 `[x, y, 名稱, 日期, 標籤 x, 標籤 y, 方向]`，方向 1 是標籤在右、-1 是在左。標籤放在海上或空白處，不要互相疊住 |

然後在 `index.html` 的程式改這幾處：

- `DIR`：標籤預設在點的右邊，疊住時在這裡指定 `left`、`top`、`bottom`。
- `m.setMaxBounds(...)`：改成新行程的 `[[南, 西], [北, 東]]`。
- `new Tiles({... attribution})`：這個腳本的底圖來自 Overture，寫 `底圖：Overture Maps`。`路線 © OpenStreetMap 貢獻者` 必須保留。
- `show(2);show(3);…`：每日固定顯示的地圖各呼叫一次，加上預設打開的那條候選路線。隱藏分頁裡的地圖不要先呼叫。

**為甚麼不用一般的地圖圖磚：**OpenStreetMap 的圖磚不准大量下載或離線使用，所以底圖是用行政區界線在瀏覽器畫的。不要把圖磚存進 repo。

**一定要用眼看每條路線。**路線伺服器會繞路或原路折返，步行路線會漏掉小巷。看到不對，就加一個沒有 `name` 的中途點再跑一次。印出 `<- CHECK` 表示座標離路太遠。

## 4. 相片

```bash
python3 skills/trip-site/scripts/stops.py ../trip.json ../made search "Dazaifu Tenmangu"
```

它把候選相片存成 `look-N.jpg`。**每張都要打開看**，檔名常常不對。選好後把檔名填進 `trip.json` 的 `photos`，再執行：

```bash
python3 skills/trip-site/scripts/stops.py ../trip.json ../made get
python3 skills/trip-site/scripts/stops.py ../trip.json ../made blocks
cp ../made/s-*.jpg ../made/photo-credits.json .
```

- 把 `blocks.html` 每一段貼在對應景點的 `</div>` 之後、`</li>` 之前。
- 只用 CC BY、CC BY-SA、CC0、公有領域，圖說的作者、授權和連結不可以刪。找不到合適的就不放相片。
- Wikimedia 常常回 429 或說太忙。腳本會等一會再試，仍然失敗就過幾分鐘再跑，不要同時開幾個。

## 5. 換掉網頁內容

每天是 `<div id="days">` 裡的一個 `<section>`：

```html
<section><span class="date">3/1（日）</span><h2>福岡 → 別府</h2>
<p class="up">9:00 起床，10:00 出發。車程約 2.5 小時</p><p class="stay">車費……</p>
<div class="map" id="m2" role="application" aria-label="福岡到別府路線地圖，可以拖動"></div>
<p class="go"><a href="https://www.google.com/maps/dir/?api=1&amp;origin=…&amp;destination=…&amp;waypoints=…%7C…&amp;travelmode=driving">在 Google 地圖開啟</a></p>
<ul class="t"><li><time>11:00</time><div><b>太宰府天滿宮</b><span>停約 1.5 小時</span></div><!-- 相片區塊 --></li></ul></section>
```

每個景點下面有導航按鈕，點一下直接開 Google 地圖導航：`<p class="nav"><a class="nv" href="https://www.google.com/maps/dir/?api=1&amp;destination=名稱&amp;destination_place_id=ChIJ…&amp;travelmode=driving">導航：名稱</a></p>`（不開車就用 `transit`）。名稱和 place id 都要換成新行程的；查不到 place id 就整個參數拿走，不要自己編。公開網站不要放住處的導航按鈕。

由上至下逐項改：

1. `<title>`、`<h1>`、頁首兩行、`<svg id="map">` 的 `aria-label`、離線地圖連結的檔名（兩處）。
2. 所有日子。每日的「天氣」一行是這次行程的預報，要重新查，寫明查詢日期，太早查不到就刪掉。每個景點只寫一句短註，時間用 `HH:MM`。景點有好幾個、不分時間的日子，`<time>` 寫日期（例如 `3/4`），`<b>` 用「、」分隔，程式會拆成幾個可以分開投票的景點。
3. 有候選路線的那天：`.tabs` 按鈕、`#rv` 選項、`<div id="r0">`、`r1`……數目和次序要一致。程式裡 `tabs('r',[0,1,2])` 的數字是每個按鈕對應的地圖編號。最多可以有兩天：第二天用 `#rv2`、`#rs2`、`q0`、`q1`……、`RT2` 和 `tabs('q',[…])`，`DAY2` 寫那天的名稱，選擇會當成一個「想去」的景點提交，Google 腳本不用改。只有一天，就刪掉第二天的 `.tabs`、`#rv2`、`#rs2` 和 `q0`、`q1` 外層的 `<div>`，並把 `RT2` 改成 `[]`；完全沒有候選路線，再刪掉 `#rv`、`#rs`，並把 `RT` 改成 `[]`。
4. 旅伴照片（`class="ph"`）和 `class="cap"` 圖說：換成主人同意公開的，或者刪掉。
5. 下半部的 `<section>`：費用、車費、`cash`、`card`、`pack`、`off`、`cars`、`rules`、`tpe`、`kart`、`fun`、`eat`、`cyrus`。按新行程重寫有用的，其餘整段刪掉。**合計要自己重新加一次。**
6. 貨幣：程式會找 `NT$` 開頭的金額換算。改 `RATE`、`money` 和 `cur` 裡的 `NT\$`、`台幣`、`HK$`、`港幣`、`#rate` 的文字和 `.cur` 兩個按鈕。只有一種貨幣就刪掉 `.cur` 和 `// currency switch` 至 `try{if(localStorage.getItem('cur')…` 那一段。
7. 額外活動投票（`#kart`，每人選一個，例如卡丁車、滑雪場）：換掉 `#kart` 的內容、`#rv3` 選項、`KT` 和 `DAY3`，`KT` 前幾項的次序要和 `#kart li` 一致，「不想玩」放最後。選擇會當成一個「想去」的景點提交，Google 腳本不用改。不要的話，刪掉整個 `#kart` 和頁首 `#cyh` 裡的連結，把 `KT` 改成 `[]`，並刪掉 `$('kvb').onclick=…` 那一句（和 `$('cyb').onclick` 在同一行，不要刪錯）。
8. 二選一投票（`#fun`）：每個 `<li data-one="1">` 是一組，`<b>` 用「、」分隔的幾項只能選一項，`<time>` 寫日期（例如 `12/30`），日期和名稱合起來就是投票的鍵。`if(name==='海生館')` 那一段是把某個景點的投票搬到 `#fun`，用不到就刪掉。不要整個 `#fun` 的話，連頁首的 `a.fn` 連結、每日的「加碼選項」和 `$('fvb').onclick=…` 那一句一起刪。`#eat`（每餐首選和後備餐廳）要按新行程重新查營業時間和休息日。
9. 投票：`SKIP` 是不用投票的項目（機場、入住、退房），`/台積電/` 是必去、不能選的景點。兩個都要換。沒有必去的，就寫 `/(?!)/`。
10. 全頁搜尋 `12/29`、`海線`、`卡丁車`、`台灣`、`NT$`、`Mo`、`Cyrus`、`mongaiwaiyin`、`splitwise`，確認沒有舊內容。`text()` 和提示文字裡的 `12/29 路線` 也要改。

**改完每一步都打開網頁看一次。**整頁只有一個 `<script>`，重複宣告一個 `const` 就會令所有功能停掉。

景點名稱同時是投票的鍵。網站公開後改名，之前投給它的票就不再計算，所以先定好名稱再發給朋友。改時間沒有影響。

## 6. 朋友投票（可選）

流程：朋友在網站剔「想去／不想去」和路線，按「提交」，選名字，網站打開已經填好的 Google 表格，朋友按一次提交。結果進試算表，網站只讀總數。朋友不用登入。

1. 複製 `google-form.gs`，改最上面的 `TITLE`、`NAMES`、`ROUTES`、`SITE`。`NAMES` 要和網頁 `<select id="cyn">` 一樣，`ROUTES` 要和 `RT` 的名稱一樣。
2. 請主人用自己的帳戶做一次：
   - 打開 `script.google.com/create`，貼上腳本，儲存。
   - 「部署」→「新增部署作業」→「網頁應用程式」。「執行身分」選自己，「誰可以存取」選「所有人」。
   - 授權。會看到「Google 尚未驗證這個應用程式」，因為這是主人自己的腳本。事先說明權限的字面範圍是查看、編輯、建立和刪除全部表單和試算表，但腳本只用自己建立的那兩份。
   - 打開 `/exec` 網址一次，看到「設定完成」，把網址交給你。
3. 打開 `那個網址?data=1`，會得到 `{"form":…,"ids":[…],"n":0,…}`。把 `index.html` 的 `const FORM=` 改成 `{"api": "…/exec", "form": "…", "ids": […]}`。
4. 改 `const TO=` 做後備收件電郵，先得到主人同意才公開。改 `TAIL`、`TAIL2` 兩句（`行程和費用暫時按……計算。`）。
5. 請主人自己提交第一票，確認網站的人數變成 1。不要用真的表格送測試票。

注意：
- 腳本靠文字格式讀票：`【想去】`、`【不想去】`、日期一行、`・時間 名稱`。不要改 `text()` 的格式。
- 表格不用登入，所以任何人都可以冒名提交。告訴主人：在試算表刪掉那一行就不計。
- 改了腳本之後，要「管理部署作業」→ 編輯 → 新版本，網址才會用新程式。

不要投票的話，刪掉 `#cyb`、`#vsum`、`#cyh`、`#rv`、`#rs`、`#rv2`、`#rs2`、`#kart`、`#fun`、`#cys`、`#mut`、`<dialog id="cyd">`，以及程式由 `// choosing mode` 至結尾的部分（保留最後的 `}`）。

## 7. 離線地圖

網站其他內容全部做好之後才做，因為它是由網站截圖而來：

```bash
npm i --prefix ../tools playwright && (cd ../tools && npx playwright install chromium)
python3 -m http.server 8000 &
NODE_PATH=../tools/node_modules node skills/trip-site/scripts/offline.js http://localhost:8000/ . trip-offline-maps.pdf
```

已經有 Chrome 的話，可以用 `CHROME=/usr/bin/google-chrome`，不用安裝瀏覽器。然後按印出的頁數改 `#ofg` 裡的 `<img src="offline-N.jpg" width="1200" height="2580">` 和「共 N 頁」。時間或路線一改，就要重做。這是示意圖，不能導航，所以保留「下載 Google 地圖離線區域」的教學，但地區要改。

## 8. 檢查和發布

把所有私人字詞（姓名、住宿、航班、訂單、電話）逐行寫進 repo 外面的 `../private.txt`，然後：

```bash
NODE_PATH=../tools/node_modules node skills/trip-site/scripts/check.js http://localhost:8000/ ../private.txt
```

全部 `ok` 之後，再用眼看手機（390px）和電腦的截圖：每張地圖的路線、標籤有沒有疊住、相片對不對、時間和開放時間有沒有衝突。

發布：由主人在 GitHub 開一個**公開** repo，或給你權限去開。推上 `main`，在 Settings → Pages 選 `main` 和 `/ (root)`。一兩分鐘後就可以打開 `https://帳戶.github.io/專案/`。`index.html` 有 `noindex`，搜尋器不會收錄，但有連結的人都看得到。

只提交網站需要的檔案。`trip.json`、`made/`、`private.txt` 都留在 repo 外面。

最後告訴主人：連結、你自己選了甚麼、哪些是估計、還有甚麼要主人做。再問一次有沒有想改的，改完重跑檢查才推上去。
