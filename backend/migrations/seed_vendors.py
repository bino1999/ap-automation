"""
Seed script — loads all 67 vendors from the MCT VISION SDN BHD vendor master PDF.
Run from the backend directory:
    venv/bin/python3 migrations/seed_vendors.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.database import SessionLocal, VendorMaster, Base, engine
import logging

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Full vendor master — sourced from vendor code PDF (MCT VISION SDN BHD)
# creditor_type matches exactly what's in the PDF creditor type column
# aliases[] covers common OCR/abbreviated name variations
# ---------------------------------------------------------------------------
VENDORS = [
    # ── 4000 series — TRADE ──────────────────────────────────────────────
    {
        "vendor_code": "4000/A03",
        "vendor_name": "ALCON LABORATORIES MALAYSIA SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["ALCON LABS MALAYSIA", "ALCON LABORATORIES (M) SDN BHD", "ALCON"],
    },
    {
        "vendor_code": "4000/C01",
        "vendor_name": "COLORPIA INTERNATIONAL (M) SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["COLORPIA INTERNATIONAL (MALAYSIA) SDN BHD", "COLORPIA"],
    },
    {
        "vendor_code": "4000/C02",
        "vendor_name": "CARL ZEISS SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["CARL ZEISS", "ZEISS SDN BHD"],
    },
    {
        "vendor_code": "4000/F01",
        "vendor_name": "FOCUS POINT VISION CARE GROUP SDN BHD (CFR-EXT10024)",
        "creditor_type": "TRADE",
        "aliases": ["FOCUS POINT VISION CARE GROUP SDN BHD CFR-EXT10024"],
    },
    {
        "vendor_code": "4000/H01",
        "vendor_name": "HOYA LENS MANUFACTURING MALAYSIA SDN BHD - TRUVIEW",
        "creditor_type": "TRADE",
        "aliases": ["HOYA LENS MFG MALAYSIA SDN BHD - TRUVIEW", "HOYA TRUVIEW"],
    },
    {
        "vendor_code": "4000/H02",
        "vendor_name": "HOYA LENS MANUFACTURING MALAYSIA SDN BHD (INST)",
        "creditor_type": "OTHERS",
        "aliases": ["HOYA LENS MFG MALAYSIA SDN BHD (INST)", "HOYA INST"],
    },
    {
        "vendor_code": "4000/I01",
        "vendor_name": "ILT OPTICS (M) SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["ILT OPTICS (MALAYSIA) SDN BHD", "ILT OPTICS"],
    },
    {
        "vendor_code": "4000/I02",
        "vendor_name": "IGEL SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["IGEL"],
    },
    {
        "vendor_code": "4000/N01",
        "vendor_name": "NATIONWIDE EXPRESS COURIER SERVICE BERHAD",
        "creditor_type": "OTHERS",
        "aliases": ["NATIONWIDE EXPRESS", "NATIONWIDE COURIER"],
    },
    {
        "vendor_code": "4000/N02",
        "vendor_name": "NOVARTIS CORPORATION (MALAYSIA) SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["NOVARTIS CORPORATION (M) SDN BHD", "NOVARTIS"],
    },
    {
        "vendor_code": "4000/P01",
        "vendor_name": "PHARMAFORTE (MALAYSIA) SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["PHARMAFORTE (M) SDN BHD", "PHARMAFORTE (MALAYSIA) SDN .BHD", "PHARMAFORTE"],
    },
    {
        "vendor_code": "4000/T03",
        "vendor_name": "TECHNO LENS SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["TECHNO LENS"],
    },
    # ── 4001 series — OTHERS ─────────────────────────────────────────────
    {
        "vendor_code": "4001/A01",
        "vendor_name": "ALLIANZ GENERAL INSURANCE COMPANY (MALAYSIA) BERHAD",
        "creditor_type": "OTHERS",
        "aliases": ["ALLIANZ GENERAL INSURANCE", "ALLIANZ"],
    },
    {
        "vendor_code": "4001/A02",
        "vendor_name": "AMGENERAL INSURANCE BERHAD",
        "creditor_type": "OTHERS",
        "aliases": ["AMGENERAL INSURANCE", "AMGENERAL"],
    },
    {
        "vendor_code": "4001/C01",
        "vendor_name": "CHEANG & ARIF",
        "creditor_type": "OTHERS",
        "aliases": ["CHEANG AND ARIF"],
    },
    {
        "vendor_code": "4001/D01",
        "vendor_name": "DSOP OFFICE SYSTEM & SUPPLIES SDN BHD",
        "creditor_type": "OTHERS",
        "aliases": ["DSOP OFFICE SYSTEM AND SUPPLIES SDN BHD", "DSOP"],
    },
    {
        "vendor_code": "4001/F01",
        "vendor_name": "FOCUS POINT - NON-TRADE",
        "creditor_type": "OTHERS",
        "aliases": ["FOCUS POINT NON-TRADE", "FOCUS POINT NON TRADE"],
    },
    {
        "vendor_code": "4001/F02",
        "vendor_name": "FOCUS POINT - INITIAL",
        "creditor_type": "OTHERS",
        "aliases": ["FOCUS POINT INITIAL"],
    },
    {
        "vendor_code": "4001/F03",
        "vendor_name": "FOCUS POINT MANAGEMENT SDN BHD",
        "creditor_type": "OTHERS",
        "aliases": ["*FOCUS POINT MANAGEMENT SDN BHD", "FOCUS POINT MANAGEMENT"],
    },
    {
        "vendor_code": "4001/F04",
        "vendor_name": "FOCUS POINT MANAGEMENT - FRANCHISE FEE",
        "creditor_type": "OTHERS",
        "aliases": ["*FOCUS POINT MANAGEMENT - FRANCHISE FEE", "FOCUS POINT MGMT FRANCHISE FEE"],
    },
    {
        "vendor_code": "4001/F05",
        "vendor_name": "FOCUS POINT VISION CARE GROUP SDN BHD (ROYALTY)",
        "creditor_type": "OTHERS",
        "aliases": ["FOCUS POINT VISION CARE SDN BHD ROYALTY", "FOCUS POINT ROYALTY"],
    },
    {
        "vendor_code": "4001/F06",
        "vendor_name": "FOCUS POINT VISION CARE GROUP SDN BHD (FRANCHISE FEE)",
        "creditor_type": "OTHERS",
        "aliases": ["FOCUS POINT FRANCHISE FEE", "FOCUS POINT VISION CARE FRANCHISE"],
    },
    {
        "vendor_code": "4001/G01",
        "vendor_name": "GD EXPRESS SDN BHD",
        "creditor_type": "OTHERS",
        "aliases": ["GDEX SDN BHD", "GD EXPRESS", "GDEX"],
    },
    {
        "vendor_code": "4001/J01",
        "vendor_name": "JOVANI & CO",
        "creditor_type": "OTHERS",
        "aliases": ["JOVANI AND CO", "JOVANI"],
    },
    {
        "vendor_code": "4001/J02",
        "vendor_name": "JAYASANGAR & CO",
        "creditor_type": "OTHERS",
        "aliases": ["JAYASANGAR AND CO", "JAYASANGAR"],
    },
    {
        "vendor_code": "4001/M01",
        "vendor_name": "MALAYSIA HOYA LENS (MACHINE GT-3000)",
        "creditor_type": "OTHERS",
        "aliases": ["*MALAYSIA HOYA LENS (MACHINE GT-3000)", "MALAYSIA HOYA LENS MACHINE"],
    },
    {
        "vendor_code": "4001/M02",
        "vendor_name": "MAXIS MOBILE SERVICES SDN BHD",
        "creditor_type": "OTHERS",
        "aliases": ["MAXIS MOBILE", "MAXIS"],
    },
    {
        "vendor_code": "4001/M03",
        "vendor_name": "MSIG INSURANCE (MALAYSIA) BHD",
        "creditor_type": "OTHERS",
        "aliases": ["MSIG INSURANCE (M) BHD", "MSIG INSURANCE", "MSIG"],
    },
    {
        "vendor_code": "4001/M04",
        "vendor_name": "MAXIS BROADBAND SDN BHD",
        "creditor_type": "OTHERS",
        "aliases": ["MAXIS BROADBAND"],
    },
    {
        "vendor_code": "4001/M05",
        "vendor_name": "M SPACE ADVERTISING DESIGN",
        "creditor_type": "OTHERS",
        "aliases": ["M-SPACE ADVERTISING DESIGN", "M SPACE ADVERTISING"],
    },
    {
        "vendor_code": "4001/O01",
        "vendor_name": "OPHTHALMATIC INSTRUMENTS (M) SDN BHD",
        "creditor_type": "OTHERS",
        "aliases": ["OPHTHALMATIC INSTRUMENTS (MALAYSIA) SDN BHD", "OPHTHALMATIC INSTRUMENTS"],
    },
    {
        "vendor_code": "4001/P01",
        "vendor_name": "PINE PAYMENT SOLUTIONS SDN BHD",
        "creditor_type": "OTHERS",
        "aliases": ["PINE PAYMENT SOLUTIONS", "PINE PAYMENT"],
    },
    {
        "vendor_code": "4001/Q01",
        "vendor_name": "QSD COMPUTER DISTRIBUTION SDN BHD",
        "creditor_type": "OTHERS",
        "aliases": ["QSD COMPUTER DISTRIBUTION", "QSD"],
    },
    {
        "vendor_code": "4001/R01",
        "vendor_name": "RELIANT MANAGEMENT CONSULTANCY SDN BHD",
        "creditor_type": "OTHERS",
        "aliases": ["RELIANT MANAGEMENT CONSULTANCY", "RELIANT MANAGEMENT"],
    },
    {
        "vendor_code": "4001/R02",
        "vendor_name": "RELIANT TAX SERVICES SDN BHD",
        "creditor_type": "OTHERS",
        "aliases": ["RELIANT TAX SERVICES", "RELIANT TAX"],
    },
    {
        "vendor_code": "4001/R03",
        "vendor_name": "RNT USAHASAMA ENTERPRISE",
        "creditor_type": "OTHERS",
        "aliases": ["RNT USAHASAMA"],
    },
    {
        "vendor_code": "4001/S01",
        "vendor_name": "SK & ASSOCIATES",
        "creditor_type": "OTHERS",
        "aliases": ["SK AND ASSOCIATES"],
    },
    {
        "vendor_code": "4001/T01",
        "vendor_name": "TENAGA NASIONAL BERHAD",
        "creditor_type": "OTHERS",
        "aliases": ["TNB", "TENAGA NASIONAL"],
    },
    {
        "vendor_code": "4001/T02",
        "vendor_name": "TELEKOM MALAYSIA BERHAD",
        "creditor_type": "OTHERS",
        "aliases": ["TM BERHAD", "TELEKOM MALAYSIA", "TM"],
    },
    # ── FV series — Focus Point Trade  ───────────────────────────────────
    {
        "vendor_code": "FV100001",
        "vendor_name": "FOCUS POINT VISION CARE GROUP SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "FOCUS POINT VISION CARE GROUP",
            "FOCUS POINT VISION CARE GROUP SDN. BHD.",
            "FOCUS POINT",
        ],
    },
    # ── VTLO series — TRADE vendors ───────────────────────────────────────
    {
        "vendor_code": "VTLO10010005",
        "vendor_name": "BAUSCH & LOMB (MALAYSIA) SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "BAUSCH & LOMB (M) SDN BHD",
            "BAUSCH AND LOMB (MALAYSIA) SDN BHD",
            "BAUSCH & LOMB MALAYSIA SDN BHD",
            "BAUSCH & LOMB",
            "B&L",
        ],
    },
    {
        "vendor_code": "VTLO10010014",
        "vendor_name": "COOPER VISION CONTACT LENS MALAYSIA SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "COOPERVISION CONTACT LENS MALAYSIA SDN BHD",
            "COOPER VISION MALAYSIA",
            "COOPER VISION",
            "COOPERVISION",
        ],
    },
    {
        "vendor_code": "VTLO10010015",
        "vendor_name": "CARL ZEISS VISION (MALAYSIA) SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "CARL ZEISS VISION (M) SDN BHD",
            "CARL ZEISS VISION MALAYSIA SDN BHD",
            "CARL ZEISS VISION",
            "ZEISS VISION",
        ],
    },
    {
        "vendor_code": "VTLO10010019",
        "vendor_name": "DKSH MALAYSIA SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["DKSH MALAYSIA", "DKSH"],
    },
    {
        "vendor_code": "VTLO10010022",
        "vendor_name": "ESSILORLUXOTTICA MALAYSIA SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "ESSILORLUXOTICCA MALAYSIA SDN BHD",
            "ESSILOR (MALAYSIA) SDN BHD",
            "ESSILOR MALAYSIA SDN BHD",
            "ESSILOR (M) SDN BHD",
            "ESSILOR MALAYSIA",
            "ESSILOR",
            "ESSILORLUXOTTICA",
        ],
    },
    {
        "vendor_code": "VTLO10010023",
        "vendor_name": "EYESTATION SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["EYESTATION"],
    },
    {
        "vendor_code": "VTLO10010028",
        "vendor_name": "ILENS SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["ILENS"],
    },
    {
        "vendor_code": "VTLO10010030",
        "vendor_name": "HORIZONE EYEWEAR SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["HORIZONE EYEWEAR", "HORIZONE"],
    },
    {
        "vendor_code": "VTLO10010031",
        "vendor_name": "APPLE VISION SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["APPLE VISION"],
    },
    {
        "vendor_code": "VTLO10010040",
        "vendor_name": "HOYA LENS MANUFACTURING MALAYSIA SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "HOYA LENS MFG MALAYSIA SDN BHD",
            "HOYA LENS MANUFACTURING (MALAYSIA) SDN BHD",
            "HOYA LENS MANUFACTURING MALAYSIA",
            "HOYA LENS MFG (M) SDN BHD",
            "HOYA LENS",
            "HOYA",
        ],
    },
    {
        "vendor_code": "VTLO10010046",
        "vendor_name": "MENICON OCULUS (M) SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "MENICON OCULUS (MALAYSIA) SDN BHD",
            "MENICON OCULUS SDN BHD",
            "MENICON OCULUS",
            "MENICON",
        ],
    },
    {
        "vendor_code": "VTLO10010054",
        "vendor_name": "SUMMIT COMPANY (M) SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "SUMMIT COMPANY (M) S/B",
            "SUMMIT COMPANY (MALAYSIA) SDN BHD",
            "SUMMIT COMPANY",
            "SUMMIT",
        ],
    },
    {
        "vendor_code": "VTLO10010123",
        "vendor_name": "OPTIC WORLD ENTERPRISE SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["OPTIC WORLD ENTERPRISE", "OPTIC WORLD"],
    },
    {
        "vendor_code": "VTLO10010217",
        "vendor_name": "BLINCON (M) SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["BLINCON (MALAYSIA) SDN BHD", "BLINCON"],
    },
    {
        "vendor_code": "VTLO10010240",
        "vendor_name": "JOHNSON & JOHNSON SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "JOHNSON AND JOHNSON SDN BHD",
            "JOHNSON & JOHNSON (M) SDN BHD",
            "JOHNSON & JOHNSON MALAYSIA",
            "JOHNSON & JOHNSON",
            "J&J",
        ],
    },
    {
        "vendor_code": "VTLO10010321",
        "vendor_name": "EYE MEDITECH SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["EYE MEDITECH"],
    },
    {
        "vendor_code": "VTLO10010330",
        "vendor_name": "PEARL VISION OPHTHALMIC LENS SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "PEARL VISION OPTHALMIC LENS SDN. BHD.",
            "PEARL VISION OPTHALMIC LENS SDN BHD",
            "PEARL VISION OPHTHALMIC LENS SDN. BHD.",
            "PEARL VISION",
        ],
    },
    {
        "vendor_code": "VTLO10010332",
        "vendor_name": "LENSMAX EDGING LAB",
        "creditor_type": "TRADE",
        "aliases": ["LENSMAX"],
    },
    {
        "vendor_code": "VTLO10010333",
        "vendor_name": "SP VISIONCARE SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["SP VISIONCARE"],
    },
    {
        "vendor_code": "VTLO10010369",
        "vendor_name": "FIRSTLOOK EYEWEAR SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["FIRSTLOOK EYEWEAR", "FIRSTLOOK"],
    },
    {
        "vendor_code": "VTLO10010370",
        "vendor_name": "BIONICS SCIENCES SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["BIONICS SCIENCES", "BIONICS"],
    },
    {
        "vendor_code": "VTLO10010422",
        "vendor_name": "DCH AURIGA (MALAYSIA) SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["DCH AURIGA (M) SDN BHD", "DCH AURIGA MALAYSIA SDN BHD", "DCH AURIGA"],
    },
    {
        "vendor_code": "VTLO10010444",
        "vendor_name": "OPTOLAB SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["OPTOLAB"],
    },
    {
        "vendor_code": "VTLO10010457",
        "vendor_name": "MALAYSIAN HOYA LENS SDN BHD",
        "creditor_type": "TRADE",
        "aliases": [
            "MALAYSIAN HOYA LENS",
            "MALAYSIA HOYA LENS SDN BHD",
            "MALAYSIAN HOYA",
        ],
    },
    {
        "vendor_code": "VTLO10010529",
        "vendor_name": "ADVANCE LENS TRADING",
        "creditor_type": "TRADE",
        "aliases": ["ADVANCE LENS TRADING SDN BHD", "ADVANCE LENS"],
    },
    {
        "vendor_code": "VTLO10010530",
        "vendor_name": "DORICON OPTICS INTERNATIONAL SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["DORICON OPTICS INTERNATIONAL", "DORICON OPTICS", "DORICON"],
    },
    {
        "vendor_code": "VTLO10010553",
        "vendor_name": "KWONG MING MALAYSIA SDN BHD",
        "creditor_type": "TRADE",
        "aliases": ["KWONG MING MALAYSIA", "KWONG MING"],
    },
]


def seed_vendors():
    db = SessionLocal()
    inserted = 0
    updated = 0
    skipped = 0

    try:
        for v in VENDORS:
            existing = db.query(VendorMaster).filter(
                VendorMaster.vendor_code == v["vendor_code"]
            ).first()

            if existing:
                # Update aliases and name if changed
                existing.vendor_name = v["vendor_name"]
                existing.creditor_type = v["creditor_type"]
                existing.aliases = v["aliases"]
                existing.active = True
                updated += 1
                print(f"  UPDATED  {v['vendor_code']} | {v['vendor_name']}")
            else:
                new_vendor = VendorMaster(
                    vendor_code=v["vendor_code"],
                    vendor_name=v["vendor_name"],
                    creditor_type=v["creditor_type"],
                    aliases=v["aliases"],
                    active=True,
                )
                db.add(new_vendor)
                inserted += 1
                print(f"  INSERTED {v['vendor_code']} | {v['vendor_name']}")

        db.commit()
        print(f"\n✓ Done. Inserted: {inserted}  Updated: {updated}  Skipped: {skipped}")
        print(f"  Total vendors in DB: {db.query(VendorMaster).count()}")

    except Exception as e:
        db.rollback()
        print(f"\n✗ ERROR: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("Seeding vendor_master table...\n")
    seed_vendors()
