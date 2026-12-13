"""Loaded (via PYTHONPATH) before mlx in the LTX process: make mx.load read weights at once.

By default MLX maps weights lazily, so they are read from disk inside the first GPU
computation. On an external or slow disk that stalls a Metal command buffer long enough
for macOS to kill it ("GPU Timeout"). Reading everything up front avoids it.
Idea from the chat-to-video project's mlxpatch.
"""
try:
    import mlx.core as mx

    _load = mx.load

    def _eager(*args, **kwargs):
        out = _load(*args, **kwargs)
        arrays = out[0] if isinstance(out, tuple) else out
        if isinstance(arrays, dict):
            mx.eval(list(arrays.values()))
        elif isinstance(arrays, mx.array):
            mx.eval(arrays)
        return out

    mx.load = _eager
except Exception:
    pass
