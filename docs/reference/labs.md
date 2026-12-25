# Optional labs

The labs require NumPy. Install the `lab` extra in a Python 3.10 or newer
virtual environment and run the examples in that environment:

```bash
python -m pip install "geometric-function-atlas[lab]"
```

## Image Lab

Generate an array, compare it to itself and apply an edge filter. Run these
commands in an empty directory so the output files have new names.

```bash
gfa image-lab sample --output ref.npy --seed 0 --size 32
gfa image-lab metrics --ref ref.npy --test ref.npy
gfa image-lab transform --input ref.npy --output out.npy --operation edge
```

```python
from geometric_function_atlas.lab import image_metrics, sample_image

ref = sample_image(seed=0, size=32)       # deterministic generated array
metrics = image_metrics(ref, ref)         # PSNR inf, SSIM 1, GMSD 0
print(metrics)
```

The Image Lab accepts finite, non-empty 2D (`H×W`) or RGB (`H×W×3`) arrays.
It applies finite coefficient-derived filters for the website's named
functions. GMSD uses the website's 2×2 prefilter, including its treatment of
odd-sized inputs. These measurements are empirical. The package does not claim analytic
special-function or conformal-warp parity.

## Cryptography Lab

The lab covers five named registry functions and two deterministic S-box
constructions. Its outputs are benchmark metrics, never security claims.
Invertibility and empirical comparisons do not prove cryptographic security.
`leaderboard(scope="website")` and `gfa crypto-lab leaderboard --scope website`
read the immutable 435-row website snapshot. The rows contain reported
metrics, not S-box values or a new security ranking.

```python
from geometric_function_atlas.lab import AES_SBOX, IDENTITY_SBOX, sbox_metrics

# Deterministic anchors: the AES S-box and the identity permutation.
aes = sbox_metrics(AES_SBOX)       # NL 112, DP 4/256, LP 1/16, ...
identity = sbox_metrics(IDENTITY_SBOX)  # poor metrics by construction
```

```bash
gfa crypto-lab metrics --reference aes
gfa crypto-lab metrics --reference identity
gfa crypto-lab construct cardioid
gfa crypto-lab leaderboard --scope website
```

For a user-supplied example, the `--sbox` option takes 256 comma-separated
integers. See [the lab commands](commands.md#optional-labs) and the
[scope of the reported metrics](../PROVENANCE.md#optional-application-labs).
