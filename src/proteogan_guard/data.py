from __future__ import annotations

import argparse
from pathlib import Path
import re
import requests

from .utils import load_config


FALLBACK_TSV = """Entry\tEntry Name\tProtein names\tOrganism\tLength\tSequence
P02768\tALBU_HUMAN\tAlbumin\tHomo sapiens (Human)\t609\tMKWVTFISLLFLFSSAYSRGVFRRDTHKSEIAHRFKDLGEENFKALVLIAFAQYLQQCPFEDHVKLVNEVTEFAKTCVADESAENCDKSLHTLFGDKLCTVATLRETYGEMADCCAKQEPERNECFLSHKDDSPDLPKLKPDPNTLCDEFKADEKKFWGKYLYEIARRHPYFYAPELLFFAKRYKAAFTECCQAADKAACLLPKLDELRDEGKASSAKQRLKCASLQKFGERAFKAWAVARLSQRFPKAEFAEVENDEMPADLPSLAADFVESKDVCKNYAEAKDVFLGMFLYEYARRHPDYSVVLLLRLAKTYETTLEKCCAAADPHECYAKVFDEFKPLVEEPQNLIKQNCELFEQLGEYKFQNALLVRYTKKVPQVSTPTLVEVSRNLGKVGSKCCKHPEAKRMPCAEDYLSVVLNQLCVLHEKTPVSDRVTKCCTESLVNRRPCFSALEVDETYVPKEFNAETFTFHADICTLSEKERQIKKQTALVELVKHKPKATKEQLKAVMDDFAAFVEKCCKADDKETCFAEEGKKLVAASQAALGL
P69905\tHBA_HUMAN\tHemoglobin subunit alpha\tHomo sapiens (Human)\t142\tMVLSPADKTNVKAAWGKVGAHAGEYGAEALERMFLSFPTTKTYFPHFDLSHGSAQVKGHGKKVADALTNAVAHVDDMPNALSALSDLHAHKLRVDPVNFKLLSHCLLVTLAAHLPAEFTPAVHASLDKFLASVSTVLTSKYR
P68871\tHBB_HUMAN\tHemoglobin subunit beta\tHomo sapiens (Human)\t147\tMVHLTPEEKSAVTALWGKVNVDEVGGEALGRLLVVYPWTQRFFESFGDLSTPDAVMGNPKVKAHGKKVLGAFSDGLAHLDNLKGTFATLSELHCDKLHVDPENFRLLGNVLVCVLAHHFGKEFTPPVQAAYQKVVAGVANALAHKYH
P01308\tINS_HUMAN\tInsulin\tHomo sapiens (Human)\t110\tMALWMRLLPLLALLALWGPDPAAAFVNQHLCGSHLVEALYLVCGERGFFYTPKTRREAEDLQVGQVELGGGPGAGSLQPLALEGSLQKRGIVEQCCTSICSLYQLENYCN
P00734\tTHRB_HUMAN\tProthrombin\tHomo sapiens (Human)\t622\tMAHVRGLQLPGCLALAALCSLVHSQHVFLAPQQARSLLQRVRRANTFLEEVRKGNLERECVEETCSYEEAFEALESSTATDVFWAKYTACETARTPRDKLAACLEGNCAEGLGTNYRGHVNITRSGIECQLWRSRYPHKPEINSTTHPGADLQENFCRNPDSSTTGPWCYTTDPTVRRQECSIPVCGQDQVTVAMTPRSEGSSVNLSPPLEQCVPDRGQQYQGRLAVTTHGLPCLAWASAQAKALSKHQDFNSAVQLVENFCRNPDGDEEGVWCYVAGKPGDFGYCDLNYCEEAVEEETGDGLDEDSDRAIEGRTATSEYQTFFNPRTFGSGEADCGLRPLFEKKSLEDKTERELLESYIDGRIVEGSDAEIGMSPWQVMLFRKSPQELLCGASLISDRWVLTAAHCLLYPPWDKNFTENDLLVRIGKHSRTRYERNIEKISMLEKIYIHPRYNWRENLDRDIALMKLKKPVAFSDYIHPVCLPDRETAASLLQAGYKGRVTGWGNLKETWTANVGKGQPSVLQVVNLPIVERPVCKDSTRIRITDNMFCAGYKPDEGKRGDACEGDSGGPFVMKSPFNNRWYQMGIVSWGEGCDRDGKYGFYTHVFRLKKWIQKVIDQFGE
"""


def parse_next_link(link_header: str | None) -> str | None:
    if not link_header:
        return None
    match = re.search(r'<([^>]+)>;\s*rel="next"', link_header)
    return match.group(1) if match else None


def fetch_uniprot_pages(cfg: dict) -> tuple[str, list[str]]:
    target_size = int(cfg["dataset"]["size"])
    page_size = min(500, target_size)

    params = {
        "query": cfg["dataset"]["query"],
        "format": "tsv",
        "fields": cfg["dataset"]["fields"],
        "size": page_size,
        "compressed": "false",
    }

    session = requests.Session()
    headers = {"Accept": "text/tab-separated-values"}

    rows: list[str] = []
    header: str | None = None
    next_url: str | None = cfg["dataset"]["uniprot_url"]

    while next_url and len(rows) < target_size:
        if next_url == cfg["dataset"]["uniprot_url"]:
            resp = session.get(next_url, params=params, headers=headers, timeout=120)
        else:
            resp = session.get(next_url, headers=headers, timeout=120)

        resp.raise_for_status()

        lines = [line for line in resp.text.splitlines() if line.strip()]
        if not lines:
            break

        if header is None:
            header = lines[0]
        elif lines[0] == header:
            lines = lines[1:]

        page_rows = lines[1:] if lines and lines[0] == header else lines
        rows.extend(page_rows)

        print(f"[data] fetched {len(rows)} UniProt rows")
        next_url = parse_next_link(resp.headers.get("Link"))

    if header is None:
        raise RuntimeError("UniProt returned no header.")

    return header, rows[:target_size]


def download(config_path: str) -> None:
    cfg = load_config(config_path)
    out = Path(cfg["paths"]["raw_uniprot_tsv"])
    out.parent.mkdir(parents=True, exist_ok=True)
    target_size = int(cfg["dataset"]["size"])

    try:
        header, rows = fetch_uniprot_pages(cfg)

        if len(rows) < min(target_size, 50):
            raise RuntimeError(f"UniProt returned too few records: {len(rows)}")

        if len(rows) < target_size:
            print(f"[data] WARNING: requested {target_size} rows but received {len(rows)} rows.")

        out.write_text(header + "\n" + "\n".join(rows) + "\n")
        print(f"[data] Wrote UniProt TSV to {out}")
        print(f"[data] Rows excluding header: {len(rows)}")

    except Exception as e:
        # Fallback is acceptable only for smoke tests. For full intended runs,
        # fail loudly instead of pretending 5 fallback proteins are enough.
        if target_size > 500:
            raise RuntimeError(
                f"Full UniProt download failed for requested size={target_size}. "
                f"Not using fallback for a full run. Original error: {e}"
            ) from e

        print(f"[data] WARNING: UniProt download failed: {e}")
        print("[data] Writing small fallback TSV so pipeline remains runnable.")
        out.write_text(FALLBACK_TSV)
        print(f"[data] Wrote fallback TSV to {out}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.yaml")
    args = parser.parse_args()
    download(args.config)


if __name__ == "__main__":
    main()
