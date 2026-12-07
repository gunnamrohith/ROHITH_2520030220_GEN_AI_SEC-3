# BERT vs GPT-2 attention visualization

## Setup in VS Code
Install Python 3.11 or 3.12 and the Microsoft Python and Python Debugger extensions. Extract the ZIP, open the attention_project folder in VS Code, and open Terminal > New Terminal.

Windows PowerShell:
```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe attention_viz.py
```
If using Python 3.12, replace -3.11 with -3.12.

macOS/Linux:
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python attention_viz.py
```
Select the .venv interpreter using Ctrl+Shift+P (Cmd+Shift+P on Mac) > Python: Select Interpreter. Then F5 can run the supplied debug configuration. First run requires internet to download both pretrained models; allow several GB of disk space. CPU is sufficient. No API key required for public models.

## Flow
1. argparse reads text, layer, head and query. Defaults: The cat sat on the mat because it was tired.; layer 5; head 3; query it.
2. AutoTokenizer converts text into IDs. BERT adds [CLS] and [SEP]; GPT-2 gets a manually prepended <|endoftext|> token. clean removes GPT-2 display markers, not model input.
3. AutoModel loads pretrained weights in eval mode with eager attention. torch.no_grad disables gradient recording. No training or text generation happens.
4. Stack attention tensors: [12, 12, N, N]. Axis order: layer, head, query position, key position. N depends on tokenizer. Default expected N=13 for BERT, 12 for GPT-2.
5. causal_check sums strictly above diagonal divided by total mass. GPT-2 should be zero to displayed precision; BERT usually positive. first_token_share averages attention to key 0 over heads and query positions separately for each layer.
6. Find first exact case-insensitive query token and print its attention row. Rows sum approximately to 1 before rounding. Missing query skips breakdown in the packaged version.
7. Save seven PNGs to outputs/ relative to working directory. Repeated runs overwrite matching filenames; different layer grid filenames remain.

## Outputs
For each model (BERT and GPT-2):
- `<model>_single_head.png`: selected layer/head, one N x N matrix.
- `<model>_layer5_all_heads.png`: 12 heads in selected layer, 3 x 4 grid (filename changes with layer).
- `<model>_mean_per_layer.png`: 12 layers, each averaged across 12 heads.
- `side_by_side.png`: selected BERT and GPT-2 heads side by side (one shared file).

Read rows as source/query tokens, columns as attended/key tokens. Purple means low, yellow high. Packaged plots use fixed 0–1 color scale; original auto-scales each panel. GPT-2 cannot attend to future positions, so upper triangle is zero. BERT can attend in both directions. A bright first column can indicate an attention sink, not necessarily semantic importance. Attention alone does not prove coreference or causation.

## Experiments
After selecting/activating your environment, run:
```bash
python attention_viz.py --layer 0 --head 0
python attention_viz.py --layer 11 --head 11
python attention_viz.py --text "The dog chased the ball because it was excited." --query it
python attention_viz.py --text "Hello world" --query world
```
Use the full .venv Python path from setup if your environment is not activated. Layer/head indices are zero-based (0–11). Compare the same query row across heads; inspect first column across layers. GPT-2 future attention should remain zero for every experiment.

## Troubleshooting and changes
Missing packages: install requirements with the same interpreter used to run. Download errors: check internet and disk space. Long text: keep within model limits (BERT 512 positions including special tokens; GPT-2 1024 including prepended token); shorter sentences make readable plots. Original script crashes if no exact `it` token or invalid positive index; packaged version validates indices and supports --query. Original retained unchanged as attention_viz_original.py. Added noninteractive plotting and fixed color scale. No model weights or generated heatmaps included. Syntax checked only; model inference and dependency installation not verified here. Exact learned attention values must be obtained by running locally.
