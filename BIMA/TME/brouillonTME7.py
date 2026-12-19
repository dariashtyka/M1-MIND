from scipy.ndimage import sobel

edge_map = lambda I: np.hypot(
    sobel(I.astype(float), 0), sobel(I.astype(float), 1)
)


def predsplit_edge(I, block, thresh, grad):
  x, y, n, m = block
  return (n > 1 and m > 1) and grad[x : x + n, y : y + m].mean() > thresh


def predmerge_edge(bn, reg, thresh, grad):
  x, y, n, m = bn[:4]
  return grad[x : x + n, y : y + m].mean() < thresh


def predsplit_hybrid(I, block, s_thresh, e_thresh, grad):
  x, y, n, m = block
  if n <= 1 or m <= 1:
    return False
  return (I[x : x + n, y : y + m].std() > s_thresh) or (
      grad[x : x + n, y : y + m].mean() > e_thresh
  )


def predmerge_hybrid(bn, reg, m_thresh, e_thresh, grad):
  x, y, n, m, _, b_mean, _ = bn
  area = sum(r[4] for r in reg)
  r_mean = sum(r[4] * r[5] for r in reg) / max(area, 1)
  return abs(b_mean - r_mean) < m_thresh and grad[x : x + n, y : y + m].mean() < e_thresh


for idx, (img, s, m_val) in enumerate(configs):
  g = edge_map(img)
  S = split(img, (0, 0, *img.shape), predsplit_hybrid, s, 25.0, g)
  M = merge(S, img, predmerge_hybrid, m_val, 25.0, g)
  plt.imshow(regions(M, img.shape), cmap="gray", vmin=0, vmax=255)
  plt.title(f"#{idx} s={s} m={m_val}")
  plt.axis("off")
  plt.show()