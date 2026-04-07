"""
LLM Service — Template-based clinical summary generator.

This module generates natural-language clinical summaries for PGx analyses.
Currently uses template-based generation. Designed to be swapped for a real
LLM provider (OpenAI, Anthropic, local model) in the future.
"""


def generate_clinical_summary(
    patient_name: str,
    drug_name: str,
    drug_generic: str,
    risk_level: str,
    affected_genes: list[dict],
    recommendations: str,
) -> str:
    """Generate a natural-language clinical summary of a PGx analysis."""

    risk_descriptions = {
        "LOW": "standard risk",
        "MODERATE": "moderate pharmacogenomic risk",
        "HIGH": "high pharmacogenomic risk",
        "CONTRAINDICATED": "contraindicated based on pharmacogenomic profile",
    }

    risk_desc = risk_descriptions.get(risk_level, "undetermined risk")

    summary_parts = [
        f"## Pharmacogenomic Analysis Summary",
        f"",
        f"**Patient:** {patient_name}",
        f"**Drug:** {drug_name} ({drug_generic})",
        f"**Overall Risk Level:** {risk_level} — {risk_desc}",
        f"",
    ]

    if affected_genes:
        summary_parts.append("### Gene-Drug Interactions Identified")
        summary_parts.append("")

        for gene_info in affected_genes:
            gene = gene_info.get("gene", "Unknown")
            genotype = gene_info.get("genotype", "Unknown")
            phenotype = gene_info.get("phenotype", "Unknown")
            gene_risk = gene_info.get("risk_level", "LOW")
            gene_rec = gene_info.get("recommendation", "")

            summary_parts.append(f"**{gene}** (Genotype: {genotype})")
            summary_parts.append(f"- Phenotype: {phenotype}")
            summary_parts.append(f"- Risk: {gene_risk}")
            if gene_rec:
                summary_parts.append(f"- Action: {gene_rec}")
            summary_parts.append("")

    summary_parts.append("### Clinical Recommendation")
    summary_parts.append("")

    if risk_level == "CONTRAINDICATED":
        summary_parts.append(
            f"⛔ **{drug_name} is CONTRAINDICATED** for this patient based on their "
            f"pharmacogenomic profile. An alternative therapy should be selected. "
            f"Consult with a clinical pharmacist or pharmacogenomics specialist."
        )
    elif risk_level == "HIGH":
        summary_parts.append(
            f"⚠️ **Significant pharmacogenomic interaction detected.** "
            f"The patient's genetic profile indicates a high risk of adverse outcomes "
            f"or reduced efficacy with {drug_name}. Consider alternative medications "
            f"or significant dose adjustments. Clinical pharmacist consultation recommended."
        )
    elif risk_level == "MODERATE":
        summary_parts.append(
            f"🔶 **Moderate pharmacogenomic interaction detected.** "
            f"Modified dosing or enhanced monitoring may be warranted for {drug_name}. "
            f"Review the gene-specific recommendations above."
        )
    else:
        summary_parts.append(
            f"✅ **No significant pharmacogenomic interactions detected.** "
            f"Standard prescribing of {drug_name} is appropriate based on the "
            f"patient's tested genetic markers."
        )

    summary_parts.append("")
    summary_parts.append(
        "*This analysis is based on current pharmacogenomic guidelines (CPIC/DPWG). "
        "Clinical judgement should always be applied. This report does not replace "
        "professional medical advice.*"
    )

    return "\n".join(summary_parts)
