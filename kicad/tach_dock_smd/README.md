# INKY.md

Instructions for Inky on this project. Inky reads this file at the start of every message, so write here what you would otherwise repeat.

## 設計の根拠
- RUNBOOK.md (https://github.com/og24715/tach-pcb/blob/main/RUNBOOK.md) に基づく Waveshare RP2040-LCD-1.28 用ドックの新規設計。既存の回路、BOM、基板、配置、生成スクリプトは参照・流用しない。相手基板の事実確認に限り PINOUT.md、WAVESHARE.md、header_check.pdf を参照可。実測を優先。
- Honda VTR250 のキー連動 12 V（充電時約 14.5 V）を保護し、5 V を VSYS (H2-18) へ。逆接、サージ、過電流を保護。CDI のタコ信号を GP15 (H1-15) に安全に渡す。High は 2.0 V 以上、過渡時も RP2040 の定格内。共通 GND は H1-20、H2-19、入力 GND。外部入力は 12 V、GND、タコのみ。相手ヘッダから 3V3/5V は取得不可。
- 円形 Ø1437.01 mil (36.5 mm)、2 層、厚さ 62.99 mil (1.6 mm)、取付穴なし。JLCPCB の白を参考。部品は相手基板と反対側のみ。ドックの穴は左右とも 2x10 全 40 穴を開ける（2026-12-26 ユーザー決定、RUNBOOK の旧 8 穴指定より優先）。はんだ付け用銅パッドは必要な 8 本のみ（穴径 0.8 mm）、残り 32 本は銅パッドなしの逃げ穴（NPTH、穴径 0.7 mm）で、ピンヘッダーを切らずにそのまま通す。相手側の突出リードは根元まで切る。ケースは基板に合わせる。
- ヘッダ列の中心は基板中心と一致する（公式 3D Drawing の STEP で確認: H1/H2 中心間隔 27.000 mm、ヘッダ中心は基板中心から 0.05 mm 以内。旧推定の USB 側へ 1.65 mm は誤りで、2026-12-26 に穴列を 1.65 mm 戻して中心一致に修正）。合体隙間 118.11 mil (3.0 mm) は推定。VSYS 電流とタコ入力波形は未確認。旧設計の値を根拠にしない。
- 成果物は新しい回路図、KiCad 基板、ガーバー、BOM、極性・向き・固定方法を含む組立注意。DRC 違反、未接続、フットプリントエラーはゼロが要求。発注・購入はユーザー判断。ファイル名に版数を入れず、リポジトリで変更する場合は README と RUNBOOK の該当箇所を同じコミットで更新。