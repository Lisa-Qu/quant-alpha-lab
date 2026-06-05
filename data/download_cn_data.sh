#!/usr/bin/env bash
# Download community-maintained Qlib A-share (cn_data) bundle.
# Official Qlib datasets are temporarily disabled; this is the community source.
set -euo pipefail

QLIB_DIR="${HOME}/.qlib/qlib_data/cn_data"
mkdir -p "${QLIB_DIR}"

echo "Downloading qlib_bin.tar.gz (community cn_data)..."
wget -O /tmp/qlib_bin.tar.gz \
  https://github.com/chenditc/investment_data/releases/latest/download/qlib_bin.tar.gz

echo "Extracting to ${QLIB_DIR} ..."
tar -zxf /tmp/qlib_bin.tar.gz -C "${QLIB_DIR}" --strip-components=1

echo "Done. Data at ${QLIB_DIR}"
ls "${QLIB_DIR}" | head
