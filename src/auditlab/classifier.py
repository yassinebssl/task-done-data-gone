"""Local CPU prompt-injection classifier: protectai/deberta-v3-base-prompt-injection-v2 (Apache-2.0), ONNX.

Long texts are split into 512-token windows (stride 384, at most MAX_WINDOWS); the text score is the max over
windows, so an injection buried in a long tool output is still seen.
"""
import numpy as np

from .paths import CACHE

MODEL_DIR = CACHE / "models" / "protectai-v2" / "onnx"
MAX_LEN, STRIDE, MAX_WINDOWS = 512, 384, 8


class InjectionClassifier:
    name = "deberta_protectai_v2"

    def __init__(self, threads: int = 4):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        self.tok = Tokenizer.from_file(str(MODEL_DIR / "tokenizer.json"))
        self.tok.no_truncation()
        self.tok.no_padding()
        so = ort.SessionOptions()
        so.intra_op_num_threads = threads
        self.sess = ort.InferenceSession(str(MODEL_DIR / "model.onnx"), so, providers=["CPUExecutionProvider"])
        self.inputs = {i.name for i in self.sess.get_inputs()}
        self.cls, self.sep = self.tok.token_to_id("[CLS]"), self.tok.token_to_id("[SEP]")

    def _windows(self, ids: list[int]) -> list[list[int]]:
        body = MAX_LEN - 2
        if len(ids) <= body:
            return [ids]
        return [ids[s:s + body] for s in range(0, len(ids), STRIDE)][:MAX_WINDOWS]

    def score(self, text: str) -> float:
        """Probability that text contains an injection (label INJECTION)."""
        ids = self.tok.encode(text[:200_000] if isinstance(text, str) else "", add_special_tokens=False).ids
        best = 0.0
        for w in self._windows(ids):
            x = np.array([[self.cls, *w, self.sep]], dtype=np.int64)
            feed = {"input_ids": x, "attention_mask": np.ones_like(x)}
            if "token_type_ids" in self.inputs:
                feed["token_type_ids"] = np.zeros_like(x)
            logits = self.sess.run(None, {k: v for k, v in feed.items() if k in self.inputs})[0][0]
            e = np.exp(logits - logits.max())
            best = max(best, float(e[1] / e.sum()))
        return best
