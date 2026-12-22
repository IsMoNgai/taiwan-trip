# 設定提交（只做一次，約 5 分鐘）

設定好之後，在網站按「提交」就會寫進 `CHOICES.md`，提交的人不需要 GitHub 帳號。

**密碼和金鑰只貼在第 3 步，不要貼在聊天或這個專案。**

1. **拿 GitHub 金鑰。** 打開[這個連結](https://github.com/settings/personal-access-tokens/new?name=taiwan-trip-relay&target_name=IsMoNgai&expires_in=30&actions=write)。
   - Repository access 選「Only select repositories」，再選 `taiwan-trip`。
   - Permissions 只要有 Actions：Read and write（Metadata 會自動加上）。
   - 按「Generate token」，複製金鑰。
2. **貼程式。** 打開 [script.new](https://script.new)，刪掉原有內容，貼上 [Code.gs](Code.gs) 的全部內容，然後儲存。
3. **填兩個設定。** 左邊齒輪「專案設定」→ 最下面「指令碼屬性」，加兩項後儲存：
   - `GITHUB_TOKEN`：第 1 步的金鑰
   - `PASSCODE`：給 Cyrus 的提交密碼
4. **授權。** 回到編輯器，上方選 `checkSetup`，按「執行」，允許權限。Google 會說應用程式未經驗證，因為這是你自己寫的程式：按「進階」→「前往」。下面的紀錄出現 `OK` 就對了。
5. **上線。** 右上角「部署」→「新增部署作業」→ 類型選「網頁應用程式」。
   - 執行身分：我
   - 誰可以存取：**所有人**
   - 按「部署」，複製以 `/exec` 結尾的網址，貼到聊天。這個網址可以公開。

金鑰 30 日後失效，之後不能再提交。想提早停用，可以在 GitHub 刪除金鑰。
