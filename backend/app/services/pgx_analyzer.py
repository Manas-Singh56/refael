"""
Pharmacogenomics Analyzer — Rule-based engine for drug-gene interaction analysis.

Maps patient genotypes to metabolizer phenotypes and cross-references against
known drug-gene interactions to produce risk assessments and clinical recommendations.
"""

METABOLIZER_MAP: dict[str, dict[str, str]] = {
    "CYP2D6": {
        "*1/*1": "normal_metabolizer",
        "*1/*2": "normal_metabolizer",
        "*2/*2": "normal_metabolizer",
        "*1/*4": "intermediate_metabolizer",
        "*1/*5": "intermediate_metabolizer",
        "*1/*10": "intermediate_metabolizer",
        "*4/*10": "intermediate_metabolizer",
        "*4/*4": "poor_metabolizer",
        "*4/*5": "poor_metabolizer",
        "*5/*5": "poor_metabolizer",
        "*1/*1xN": "ultra_rapid_metabolizer",
        "*2/*2xN": "ultra_rapid_metabolizer",
    },
    "CYP2C19": {
        "*1/*1": "normal_metabolizer",
        "*1/*2": "intermediate_metabolizer",
        "*1/*3": "intermediate_metabolizer",
        "*2/*2": "poor_metabolizer",
        "*2/*3": "poor_metabolizer",
        "*3/*3": "poor_metabolizer",
        "*17/*17": "ultra_rapid_metabolizer",
        "*1/*17": "rapid_metabolizer",
    },
    "CYP2C9": {
        "*1/*1": "normal_metabolizer",
        "*1/*2": "intermediate_metabolizer",
        "*1/*3": "intermediate_metabolizer",
        "*2/*2": "poor_metabolizer",
        "*2/*3": "poor_metabolizer",
        "*3/*3": "poor_metabolizer",
    },
    "CYP3A4": {
        "*1/*1": "normal_metabolizer",
        "*1/*22": "intermediate_metabolizer",
        "*22/*22": "poor_metabolizer",
    },
    "DPYD": {
        "*1/*1": "normal_metabolizer",
        "*1/*2A": "intermediate_metabolizer",
        "*2A/*2A": "poor_metabolizer",
    },
}

PHENOTYPE_DISPLAY: dict[str, str] = {
    "normal_metabolizer": "Normal Metabolizer",
    "intermediate_metabolizer": "Intermediate Metabolizer",
    "poor_metabolizer": "Poor Metabolizer",
    "ultra_rapid_metabolizer": "Ultra-rapid Metabolizer",
    "rapid_metabolizer": "Rapid Metabolizer",
    "unknown": "Unknown / Not Classified",
}

RISK_PRIORITY = {
    "LOW": 0,
    "MODERATE": 1,
    "HIGH": 2,
    "CONTRAINDICATED": 3,
}


def get_phenotype(gene_symbol: str, genotype: str) -> str:
    """Map a genotype (e.g. *1/*4) to a metabolizer phenotype for a given gene."""
    return METABOLIZER_MAP.get(gene_symbol, {}).get(genotype, "unknown")


def get_phenotype_display(phenotype: str) -> str:
    return PHENOTYPE_DISPLAY.get(phenotype, "Unknown")


def annotate_genetic_profile(
    genetic_profile: dict[str, str],
) -> list[dict[str, str]]:
    """Annotate a patient's genetic profile with phenotype information."""
    summary = []
    for gene, genotype in genetic_profile.items():
        phenotype = get_phenotype(gene, genotype)
        summary.append(
            {
                "gene": gene,
                "genotype": genotype,
                "phenotype": get_phenotype_display(phenotype),
                "description": _phenotype_description(gene, phenotype),
            }
        )
    return summary


def analyze_interaction(
    patient_genetic_profile: dict[str, str],
    drug_pgx_info: dict[str, dict],
) -> dict:
    """
    Analyze drug-gene interactions for a patient.

    Args:
        patient_genetic_profile: {"CYP2D6": "*4/*4", "CYP2C19": "*1/*1", ...}
        drug_pgx_info: {"CYP2D6": {"poor_metabolizer": {"risk_level": "HIGH", "recommendation": "..."}}}

    Returns:
        {"risk_level": "HIGH", "affected_genes": [...], "recommendations": "..."}
    """
    affected_genes = []
    overall_risk = "LOW"
    recommendations = []

    for gene_symbol, phenotype_actions in drug_pgx_info.items():
        if gene_symbol not in patient_genetic_profile:
            continue

        genotype = patient_genetic_profile[gene_symbol]
        phenotype = get_phenotype(gene_symbol, genotype)

        if phenotype == "unknown" or phenotype == "normal_metabolizer":
            affected_genes.append(
                {
                    "gene": gene_symbol,
                    "genotype": genotype,
                    "phenotype": get_phenotype_display(phenotype),
                    "risk_level": "LOW",
                    "recommendation": (
                        "Standard dosing appropriate."
                        if phenotype == "normal_metabolizer"
                        else "Genotype not classified. Clinical judgement advised."
                    ),
                }
            )
            continue

        if phenotype in phenotype_actions:
            action = phenotype_actions[phenotype]
            risk = action.get("risk_level", "LOW")
            rec = action.get("recommendation", "")

            affected_genes.append(
                {
                    "gene": gene_symbol,
                    "genotype": genotype,
                    "phenotype": get_phenotype_display(phenotype),
                    "risk_level": risk,
                    "recommendation": rec,
                }
            )

            if RISK_PRIORITY.get(risk, 0) > RISK_PRIORITY.get(overall_risk, 0):
                overall_risk = risk

            recommendations.append(rec)
        else:
            affected_genes.append(
                {
                    "gene": gene_symbol,
                    "genotype": genotype,
                    "phenotype": get_phenotype_display(phenotype),
                    "risk_level": "LOW",
                    "recommendation": "No specific PGx guidance for this phenotype.",
                }
            )

    combined_recs = "\n\n".join(recommendations) if recommendations else (
        "No significant pharmacogenomic interactions detected. Standard prescribing applies."
    )

    return {
        "risk_level": overall_risk,
        "affected_genes": affected_genes,
        "recommendations": combined_recs,
    }


def _phenotype_description(gene: str, phenotype: str) -> str:
    """Generate a human-readable description of a gene phenotype."""
    descs = {
        "normal_metabolizer": f"Normal {gene} enzyme activity. Standard drug metabolism expected.",
        "intermediate_metabolizer": f"Reduced {gene} enzyme activity. Some drugs may be metabolized more slowly.",
        "poor_metabolizer": f"Significantly reduced {gene} enzyme activity. Many substrates will accumulate or fail to activate.",
        "ultra_rapid_metabolizer": f"Increased {gene} enzyme activity. Prodrugs may be activated too rapidly; active drugs may be cleared too fast.",
        "rapid_metabolizer": f"Increased {gene} enzyme activity. May require dose adjustments for some substrates.",
    }
    return descs.get(phenotype, f"Phenotype for {gene} could not be determined from the provided genotype.")


def find_alternatives(
    target_drug_class: str,
    patient_genetic_profile: dict[str, str],
    all_drugs: list,
    exclude_drug_id: str | None = None,
) -> list[dict]:
    """
    Find alternative drugs in the same class with lower risk.

    Returns a list sorted by risk (lowest first), each entry:
    {drug_id, drug_name, generic_name, drug_class, risk_level, recommendation}
    """
    alternatives = []
    for drug in all_drugs:
        if str(drug.id) == exclude_drug_id:
            continue
        if drug.drug_class.lower() != target_drug_class.lower():
            continue

        result = analyze_interaction(
            patient_genetic_profile=patient_genetic_profile,
            drug_pgx_info=drug.pgx_info or {},
        )
        alternatives.append(
            {
                "drug_id": str(drug.id),
                "drug_name": drug.name,
                "generic_name": drug.generic_name,
                "drug_class": drug.drug_class,
                "risk_level": result["risk_level"],
                "recommendation": (
                    "Standard dosing appropriate for this genetic profile."
                    if result["risk_level"] == "LOW"
                    else result["recommendations"].split("\n")[0]
                ),
            }
        )

    # Sort by risk priority (lowest first)
    alternatives.sort(key=lambda x: RISK_PRIORITY.get(x["risk_level"], 0))
    return alternatives


def analyze_multi_drug_interactions(
    patient_genetic_profile: dict[str, str],
    drugs: list,
) -> dict:
    """
    Analyze multiple drugs together, detecting enzyme competition.

    Returns:
    {
        "overall_risk": str,
        "per_drug_results": [{drug_id, drug_name, risk_level, ...}, ...],
        "interaction_warnings": [{warning, genes_involved, drugs_involved, severity}, ...],
    }
    """
    per_drug_results = []
    enzyme_usage: dict[str, list[str]] = {}  # gene -> [drug_names]
    overall_risk = "LOW"

    for drug in drugs:
        result = analyze_interaction(
            patient_genetic_profile=patient_genetic_profile,
            drug_pgx_info=drug.pgx_info or {},
        )
        per_drug_results.append(
            {
                "drug_id": str(drug.id),
                "drug_name": drug.name,
                "risk_level": result["risk_level"],
                "affected_genes": result["affected_genes"],
                "recommendations": result["recommendations"],
            }
        )

        if RISK_PRIORITY.get(result["risk_level"], 0) > RISK_PRIORITY.get(overall_risk, 0):
            overall_risk = result["risk_level"]

        # Track which enzymes each drug uses
        for gene_symbol in (drug.pgx_info or {}):
            if gene_symbol in patient_genetic_profile:
                enzyme_usage.setdefault(gene_symbol, []).append(drug.name)

    # Detect enzyme competition
    interaction_warnings = []
    for gene, drug_names in enzyme_usage.items():
        if len(drug_names) < 2:
            continue
        phenotype = get_phenotype(gene, patient_genetic_profile.get(gene, ""))
        if phenotype in ("poor_metabolizer", "intermediate_metabolizer"):
            severity = "HIGH" if phenotype == "poor_metabolizer" else "MODERATE"
            interaction_warnings.append(
                {
                    "warning": (
                        f"Enzyme competition: {', '.join(drug_names)} are all metabolized by {gene}. "
                        f"Patient is a {get_phenotype_display(phenotype)} for {gene}, "
                        f"which may cause dangerous accumulation of one or both drugs."
                    ),
                    "genes_involved": [gene],
                    "drugs_involved": drug_names,
                    "severity": severity,
                }
            )
            # Escalate overall risk if competition detected on impaired enzyme
            if RISK_PRIORITY.get(severity, 0) > RISK_PRIORITY.get(overall_risk, 0):
                overall_risk = severity
        elif phenotype == "normal_metabolizer":
            interaction_warnings.append(
                {
                    "warning": (
                        f"Note: {', '.join(drug_names)} share {gene} for metabolism. "
                        f"Patient has normal {gene} activity, but concurrent use may still "
                        f"lead to competitive inhibition. Monitor for side effects."
                    ),
                    "genes_involved": [gene],
                    "drugs_involved": drug_names,
                    "severity": "LOW",
                }
            )

    return {
        "overall_risk": overall_risk,
        "per_drug_results": per_drug_results,
        "interaction_warnings": interaction_warnings,
    }
