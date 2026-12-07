"""docs/スケジュール.md のタスクを GitHub の Issue・マイルストーン・ラベルとして登録する。

使い方: python3 scripts/create_issues.py <owner/repo>
一度だけ実行する想定（同じタイトルの Issue があればスキップする）。
"""
import json
import subprocess
import sys

REPO = sys.argv[1]

MILESTONES = {
    1: ("第1週：土台づくり", "2026-12-13T21:00:00+09:00", "スマホで地図が開き、歩いた道が記録される"),
    2: ("第2週：ゲームにする", "2026-12-20T21:00:00+09:00", "新しい道を歩くとガチャが引けて、言葉が出る"),
    3: ("第3週：磨いて公開", "2026-12-27T21:00:00+09:00", "人に見せられる状態にして、公開・発表する"),
}

LABELS = {
    "担当:自分": "f9a825",
    "担当:Claude": "7e57c2",
    "担当:一緒": "26a69a",
    "実地テスト": "e53935",
}

# (週, 期限, 担当ラベル, タイトル, 完了の条件)
TASKS = [
    (1, "2026-12-08", ["担当:自分", "担当:Claude"], "開発環境のセットアップ", "Xcode ライセンス同意・Node.js・GitHub CLI が入り、`gh auth status` が通る"),
    (1, "2026-12-08", ["担当:Claude"], "GitHub リポジトリを作り、書類を上げる", "リポジトリに docs/ が上がり、Issue とマイルストーンが登録されている"),
    (1, "2026-12-09", ["担当:自分"], "仕様書のレビュー＆確定", "仕様書 §11「決めなければいけないこと」が全部埋まっている"),
    (1, "2026-12-09", ["担当:Claude"], "アプリの雛形を作って公開する", "GitHub Pages の URL をスマホで開くと「道」と表示される"),
    (1, "2026-12-10", ["担当:Claude"], "地図と現在地の表示", "スマホで地図が出て、自分の位置に印がつく"),
    (1, "2026-12-11", ["担当:Claude"], "歩くモード（位置の記録）", "ON にして歩くと、通った線が地図に引かれる"),
    (1, "2026-12-13", ["担当:Claude"], "道路データの取得と道の判定", "歩いた線が、地図上の「道」単位で光る"),
    (1, "2026-12-13", ["担当:自分", "実地テスト"], "【実地テスト①】いつもの帰り道を記録してみる", "実際の帰り道で使い、気づいたことをこの Issue にコメントする"),
    (2, "2026-12-14", ["担当:Claude"], "いつもの道を指でなぞって登録", "なぞった道が「いつもの道」として灰色になる"),
    (2, "2026-12-15", ["担当:Claude"], "道の3分類と地図の色分け", "いつもの／知ってる／未踏が色で見分けられる。開拓率が出る"),
    (2, "2026-12-16", ["担当:Claude"], "ガチャ券のしくみ", "未踏の道を歩くと、ガチャ券が多くたまる"),
    (2, "2026-12-17", ["担当:Claude"], "道箱の開封画面と演出", "券を使って箱を開けると、レア度に応じた演出で言葉が出る"),
    (2, "2026-12-18", ["担当:一緒"], "ガチャの中身（言葉）100本をつくる", "words.json に自分が選んだ言葉が100本以上入っている"),
    (2, "2026-12-18", ["担当:Claude"], "図鑑", "拾った言葉が一覧で見られ、カテゴリ・レア度で絞り込める"),
    (2, "2026-12-20", ["担当:自分", "実地テスト"], "【実地テスト②】新しい道で帰ってみる", "3日以上、新しい道で帰って遊ぶ。「楽しいか」の感想をコメントする"),
    (3, "2026-12-21", ["担当:Claude"], "シェア用の言葉カード画像", "ボタン1つで X や LINE にカード画像を送れる"),
    (3, "2026-12-22", ["担当:Claude"], "はじめての説明と安全の注意", "初めて開いた人が、説明を見ていつもの道まで登録できる"),
    (3, "2026-12-23", ["担当:一緒"], "デザインの仕上げとアプリアイコン", "自分が「スクショを撮りたい」と思える見た目になっている"),
    (3, "2026-12-24", ["担当:一緒"], "言葉を200本に増やす", "words.json が200本以上になっている"),
    (3, "2026-12-25", ["担当:自分", "実地テスト"], "【友人テスト】3人に使ってもらう", "3人の感想が集まっている"),
    (3, "2026-12-26", ["担当:Claude"], "不具合の修正", "友人テストで出た致命的な問題がなくなっている"),
    (3, "2026-12-27", ["担当:自分", "担当:Claude"], "公開＆X で発表", "発表の投稿をしている。README に URL と遊び方が書かれている"),
]


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


for name, color in LABELS.items():
    gh("label", "create", name, "--color", color, "--repo", REPO, "--force")

existing_ms = {m["title"]: m["number"] for m in json.loads(gh("api", f"repos/{REPO}/milestones?state=all"))}
ms_number = {}
for week, (title, due, desc) in MILESTONES.items():
    if title not in existing_ms:
        out = gh("api", f"repos/{REPO}/milestones", "-f", f"title={title}", "-f", f"due_on={due}", "-f", f"description={desc}")
        existing_ms[title] = json.loads(out)["number"]
    ms_number[week] = title

existing_issues = {i["title"] for i in json.loads(gh("issue", "list", "--repo", REPO, "--state", "all", "--limit", "200", "--json", "title"))}

for week, due, labels, title, done in TASKS:
    full_title = f"[{due[5:].replace('-', '/')}] {title}"
    if full_title in existing_issues:
        print("skip:", full_title)
        continue
    body = (
        f"**期限**: {due} 21:00\n\n"
        f"**完了の条件**\n- [ ] {done}\n\n"
        "終わったらこの Issue を閉じてください（閉じた＝完了の合図）。\n\n"
        "参照: [スケジュール](../blob/main/docs/スケジュール.md)"
    )
    args = ["issue", "create", "--repo", REPO, "--title", full_title, "--body", body, "--milestone", ms_number[week]]
    for label in labels:
        args += ["--label", label]
    print(gh(*args).strip())
