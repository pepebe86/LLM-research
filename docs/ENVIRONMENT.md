# Testumgebung, Hardware & Runtime-Konfiguration

Dieses Dokument spezifiziert die Hard- und Software-Umgebung der lokalen **oMLX**-Evaluierungsläufe, um Messwerte zu Token-Durchsatz (`PP`/`TG`), Latenz (`TTFT`/`TPOT`/`E2E`) und Speicherbedarf (`Peak MLX`) eindeutig einzuordnen.

---

## 1. Referenz-Hardware (Apple Silicon)

| Komponente | Spezifikation |
| :--- | :--- |
| **System** | Apple Mac Studio (`M5 Max`) |
| **Compute** | 18-Core CPU / 40-Core GPU |
| **Unified Memory** | 128 GB |
| **Speicher-Tuning (macOS)** | `sysctl iogpu.wired_limit_mb=114688` (~112 GB für MLX/GPU freigegeben; verhindert frühzeitiges Paging bei großen MoEs & Langkontext) |
| **Betriebsziel** | Zero-Swap-Betrieb innerhalb des 112-GB-Wired-Limits |

---

## 2. Inferenz-Engine (`oMLX`)

* **Endpoint:** Lokale OpenAI-kompatible API (`http://localhost:8000/v1`)
* **Engine-Modus:** `Auto`
* **Kontext-Profil (Speed-Sweeps):** `code_mixed` (`PP1024` bis `PP131072`, `TG128` sowie `TG1024` in `eval_results/speed_tg1024/`)
* **Continuous Batching:** Gemessen bei `1x`, `2x`, `4x` und `8x` parallelen Requests (`PP1024 / TG128` bzw. `TG1024`)
* **Modell-Isolation:** Sequentielle Ausführung; nach Abschluss aller Cases eines Modells erfolgt ein expliziter Unload über `POST /v1/models/{model_id}/unload`, sodass KV-Cache-Reste nachfolgende Messungen nicht verfälschen.

---

## 3. Quantisierungs- & Modellvarianten

In `eval_results/` kommen je nach Modellfamilie unterschiedliche MLX-Quantisierungsformate zum Einsatz, die direkt im Modell-Dateinamen codiert sind:

| Suffix / Tag | Bedeutung |
| :--- | :--- |
| `oQ4e-mtp` | oMLX-optimierte 4-Bit-Quantisierung inkl. Multi-Token-Prediction (MTP) Draft-Heads |
| `oQ4e-fp16-mtp` | 4-Bit-Gewichte mit FP16-MTP-Komponenten |
| `oQ4e` | oMLX-optimierte 4-Bit-Quantisierung ohne MTP |
| `MXFP4-Q8` | 4-Bit Microscaling-FP für MoE-Gewichte, kombiniert mit 8-Bit für kritische Layer |
| `MLX-4bit` / `4bit` | Standard-MLX-4-Bit-Quantisierung |

### Varianten-Suffixe in Ergebnisdateien
* *Kein Suffix:* Standard-Konfiguration (mit aktiviertem Thinking, sofern das Modell Reasoning unterstützt).
* `__no-think`: Explizit deaktiviertes Reasoning (`enable_thinking=false`, `reasoning_effort=none`).
* `__effort-low`: Reduziertes Reasoning-Budget (`reasoning_effort=low`).
* `__kiro`: Cloud-Referenzlauf über `kiro-cli` (`offline_no_tools: true`).
