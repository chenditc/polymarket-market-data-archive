# 下载、校验与恢复

快照：`snapshot-2026-10-07`。录制日期截至 2026-10-07，归档完成于
2026-12-01；快照名称不是最近更新日期。

需要 GitHub CLI（`gh`）、支持 Zstandard 的 `tar` / `zstd`；逐文件校验脚本
只需要 Python 3 标准库。仓库中的目录文件可以单独克隆，数据分片在 Release 中。

## 按需选择分片

`catalog/manifest.json` 包含每个原文件的 `dataset`、UTC `date`、相对 `path`、
`size`、`lines`、`sha256` 和所在 `asset`。例如查找 2026-10-07 的 BBA 数据：

```sh
git clone https://github.com/chenditc/polymarket-market-data-archive.git
cd polymarket-market-data-archive
python3 - <<'PY'
import json
with open('catalog/manifest.json') as f:
    manifest = json.load(f)
assets = sorted({row['asset'] for row in manifest['files']
                 if row['dataset'] == 'bba_1s' and row['date'] == '2026-10-07'})
print('\n'.join(assets))
PY
```

一个分片可能包含多个日期的文件；使用清单中的相对路径选择所需原文件。
`catalog/shards.csv` 提供每片的直接下载链接及 SHA-256。

## 下载并校验一片

下面以第一片为例。从仓库根目录执行：

```sh
mkdir -p downloads restored/part-0001
gh release download snapshot-2026-10-07 \
  --repo chenditc/polymarket-market-data-archive \
  --pattern 'part-0001-*.tar.zst' --dir downloads
python3 - <<'PY'
import hashlib, json
from pathlib import Path
manifest = json.loads(Path('catalog/manifest.json').read_text())
part = next(p for p in manifest['parts'] if p['part'] == 1)
path = Path('downloads') / part['asset']
h = hashlib.sha256()
with path.open('rb') as f:
    for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
        h.update(block)
assert path.stat().st_size == part['compressed_bytes']
assert h.hexdigest() == part['sha256']
print('Shard SHA-256 matches:', path.name)
PY
tar --zstd -xf downloads/part-0001-*.tar.zst -C restored/part-0001
python3 tools/verify_files.py restored/part-0001
```

每片自带 `MANIFEST.json`。建议每片解压到独立目录，避免多个分片的同名清单相互覆盖。

## 下载全部分片

全部压缩分片约 13.98 GB，完全解压后的原文件共 329.50 GB；同时保留两者需要额外空间。

```sh
mkdir -p downloads
gh release download snapshot-2026-10-07 \
  --repo chenditc/polymarket-market-data-archive \
  --pattern '*.tar.zst' --pattern SHA256SUMS --dir downloads
(cd downloads && sha256sum -c SHA256SUMS)
```

完整清单既在仓库 `catalog/manifest.json`，也作为 Release 的 `manifest.json`
附件发布；两份字节完全一致。清单本身的 SHA-256 记录在 `catalog/snapshot.json`。

## 行格式和已知异常

原始文件均以 `.jsonl` 命名，归档保留其每一个原始字节，包括原换行、重复记录和异常填充。
原始行数不是唯一事件数。`catalog/source-anomalies.json` 记录了四处已知异常：

- 两行只有 NUL 填充，没有 JSON 记录。
- 两行在有效 JSON 前带有 NUL 前缀。

用于分析时，可以在内存中去掉已知 NUL 前缀并跳过纯填充行；原文件哈希校验应在任何
处理之前进行。不要把所有未知解析错误都当成填充或静默跳过。

## 校验记录的含义

归档时，每个分片都在本地完整解压，核对每个原文件的 SHA-256、字节数和行数。
上传后，GitHub 返回的整个压缩文件的 SHA-256 和大小必须与该分片一致，才允许清理
对应本地源文件；没有远端摘要时使用完整下载还原校验。

最终检查覆盖全部 330 片、15,421 个原文件、329,501,231,170 字节；还核对了最终
清单和校验列表。仓库中的 `catalog/snapshot.json` 保存完成时间、摘要和统计结果。
