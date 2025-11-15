# awpcopilot/workflows/stages/stage03_relevance_filtering/pipeline/area_synonyms.py
from __future__ import annotations
from typing import List, Dict

# resolves an area name to its canonical form defined in the synonym dictionary
def _canonical_key(name: str) -> str:
    stripped = name.strip()
    for key in AREA_SYNONYMS:
        if key.lower() == stripped.lower():
            return key
    return stripped


# returns a list of canonical term and all its synonyms, deduplicated and case-insensitive
def get_synonyms(area: str) -> List[str]:
    canonical = _canonical_key(area)
    synonyms = AREA_SYNONYMS.get(canonical, [])
    seen: set[str] = set()
    ordered: List[str] = []
    for term in [canonical, *synonyms]:
        lowered = term.lower()
        if lowered not in seen:
            seen.add(lowered)
            ordered.append(term)
    return ordered


# builds a space-separated string of canonical name and synonyms for similarity search
def build_similarity_search_string(area: str) -> str:
    return " ".join(get_synonyms(area))


# dictionary of canonical area names mapped to lists of synonyms
AREA_SYNONYMS: dict[str, list[str]] = {
    "Change Management": [
        "Change Control", "Change Governance", "Change Process Management",
        "Release Management", "Configuration Change"
    ],
    "Patch Management": [
        "Software Update Management", "Patch Deployment", "Update Management",
        "Patch Governance"
    ],
    "User Access Management": [
        "Identity and Access Management", "IAM", "User Provisioning",
        "Access Control Administration", "Account Management"
    ],
    "Disaster Recovery": [
        "DR", "Disaster Recovery Planning", "IT Service Continuity",
        "Recovery Planning"
    ],
    "Business Continuity": [
        "BCM", "Business Continuity Planning", "Continuity of Operations",
        "COOP", "Business Resilience"
    ],
    "Vulnerability Management": [
        "Vuln Management", "Vulnerability Assessment",
        "Vulnerability Remediation", "Security Patch Management"
    ],
    "ICT Risk Management": [
        "IT Risk Management", "Information and Communication Technology Risk",
        "Technology Risk Management", "Operational IT Risk"
    ],
    "Incident Response": [
        "IR", "Cyber Incident Response", "Incident Handling", "Incident Management"
    ],
    "Third Party Management": [
        "Vendor Management", "Supplier Management",
        "Third Party Risk Management", "TPRM", "Outsourcing Governance"
    ],
    "Data Protection": [
        "Data Privacy", "Information Protection", "Privacy Management",
        "Data Security"
    ],
    "Data Retention": [
        "Records Retention", "Information Retention", "Data Archiving",
        "Retention Policy Management"
    ],
    "Access Management": [
        "IAM", "Access Control", "Identity Management",
        "Authorization Management", "Privilege Management"
    ],
    "Information Security Management System (ISMS)": [
        "ISMS", "Security Management System",
        "ISO 27001 Management System", "Information Security Governance"
    ],
    "Asset Management": [
        "IT Asset Management", "Hardware and Software Inventory",
        "Configuration Management Database", "CMDB", "Asset Inventory"
    ],
    "Cryptography": [
        "Encryption", "Crypto Management", "Key Management",
        "Cryptographic Controls"
    ],
    "Information Security Incident Management": [
        "Security Incident Management", "Cybersecurity Incident Response",
        "IS Incident Management", "Incident Handling"
    ],
    "Incident Management": [
        "Event Management", "Service Incident Management",
        "Problem Handling", "Major Incident Management"
    ],
    "Data Loss Prevention & Detection": [
        "DLP", "Data Leakage Prevention", "Data Exfiltration Detection",
        "Information Loss Prevention"
    ],
    "Cyber Threat Intelligence": [
        "CTI", "Threat Intel", "Cyber Intelligence",
        "Threat Analysis", "Intelligence Gathering"
    ],
    "Penetration Testing": [
        "Pen Test", "Security Testing", "Ethical Hacking", "Red Teaming"
    ],
    "Network Segmentation": [
        "Segmentation", "Network Isolation", "Subnetting",
        "Micro Segmentation", "Security Zoning"
    ],
    "Firmware & Patch Management": [
        "Firmware Update Management", "Firmware Patching",
        "Patch Management", "Embedded Patch Management"
    ],
    "Real-Time Monitoring & Alerting": [
        "Continuous Monitoring", "Security Monitoring",
        "Real Time Alerts", "SIEM Monitoring", "Event Alerting"
    ],
    "Physical Security": [
        "Facility Security", "Perimeter Security",
        "Physical Access Control", "Building Security"
    ],
    "Contract Management": [
        "Agreement Management", "Contract Lifecycle Management",
        "CLM", "Supplier Contract Governance"
    ]
}