"""Database seeding with realistic pharmacogenomics data."""

import logging
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.user import User
from app.models.patient import Patient
from app.models.drug import Drug
from app.models.gene import Gene

logger = logging.getLogger(__name__)

SEED_GENES = [
    {
        "symbol": "CYP2D6",
        "name": "Cytochrome P450 2D6",
        "chromosome": "22",
        "known_variants": ["*1", "*2", "*4", "*5", "*10", "*1xN", "*2xN"],
        "clinical_significance": "Metabolizes approximately 25% of clinically used drugs including codeine, tramadol, tamoxifen, and many antidepressants.",
    },
    {
        "symbol": "CYP2C19",
        "name": "Cytochrome P450 2C19",
        "chromosome": "10",
        "known_variants": ["*1", "*2", "*3", "*17"],
        "clinical_significance": "Key enzyme for clopidogrel activation and metabolism of PPIs, some antidepressants, and antifungals.",
    },
    {
        "symbol": "CYP2C9",
        "name": "Cytochrome P450 2C9",
        "chromosome": "10",
        "known_variants": ["*1", "*2", "*3"],
        "clinical_significance": "Metabolizes warfarin, phenytoin, and many NSAIDs. Variants significantly affect warfarin dosing.",
    },
    {
        "symbol": "CYP3A4",
        "name": "Cytochrome P450 3A4",
        "chromosome": "7",
        "known_variants": ["*1", "*22"],
        "clinical_significance": "The most abundant CYP enzyme, metabolizing approximately 50% of all drugs including statins, immunosuppressants, and many cancer drugs.",
    },
    {
        "symbol": "DPYD",
        "name": "Dihydropyrimidine Dehydrogenase",
        "chromosome": "1",
        "known_variants": ["*1", "*2A"],
        "clinical_significance": "Rate-limiting enzyme for fluoropyrimidine catabolism. Deficiency can cause severe, potentially fatal toxicity from 5-FU and capecitabine.",
    },
    {
        "symbol": "SLCO1B1",
        "name": "Solute Carrier Organic Anion Transporter Family Member 1B1",
        "chromosome": "12",
        "known_variants": ["*1", "*5", "*15"],
        "clinical_significance": "Facilitates hepatic uptake of statins. Decreased function variants strongly increase the risk of statin-induced myopathy.",
    },
    {
        "symbol": "HLA-B",
        "name": "Major Histocompatibility Complex, Class I, B",
        "chromosome": "6",
        "known_variants": ["*15:02", "*57:01"],
        "clinical_significance": "Involved in immune system regulation. Specific variants (*15:02, *57:01) strongly predict severe hypersensitivity reactions to certain drugs like carbamazepine and abacavir.",
    },
    {
        "symbol": "NUDT15",
        "name": "Nudix Hydrolase 15",
        "chromosome": "13",
        "known_variants": ["*1", "*3", "*2"],
        "clinical_significance": "Catalyzes conversion of thiopurine metabolites. Defective alleles strongly increase risk of thiopurine-induced leukopenia.",
    },
    {
        "symbol": "TPMT",
        "name": "Thiopurine S-methyltransferase",
        "chromosome": "6",
        "known_variants": ["*1", "*2", "*3A", "*3C"],
        "clinical_significance": "Catalyzes S-methylation of thiopurine drugs. Variants are a major genetic determinant of thiopurine-induced toxicity.",
    },
]

SEED_DRUGS = [
    {
        "name": "Codeine",
        "generic_name": "codeine phosphate",
        "drug_class": "Opioid Analgesic",
        "description": "Opioid prodrug converted to morphine by CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Avoid codeine use due to lack of efficacy. Use alternative analgesic.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Avoid codeine use due to high risk of toxicity. Use alternative.",
                },
            }
        },
    },
    {
        "name": "Tramadol",
        "generic_name": "tramadol hydrochloride",
        "drug_class": "Opioid Analgesic",
        "description": "Centrally-acting analgesic partially activated by CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Reduced efficacy. Avoid tramadol or monitor closely.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Avoid tramadol due to risk of toxicity and seizures.",
                },
            }
        },
    },
    {
        "name": "Hydrocodone",
        "generic_name": "hydrocodone bitartrate",
        "drug_class": "Opioid Analgesic",
        "description": "Opioid analgesic activated to hydromorphone by CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider alternative due to reduced analgesic effect.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Monitor for unexpected side effects or toxicity.",
                },
            }
        },
    },
    {
        "name": "Clopidogrel",
        "generic_name": "clopidogrel bisulfate",
        "drug_class": "Antiplatelet Agent",
        "description": "Prodrug requiring CYP2C19-mediated activation.",
        "pgx_info": {
            "CYP2C19": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Avoid clopidogrel. Use alternative (e.g., prasugrel, ticagrelor).",
                },
                "intermediate_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider alternative antiplatelet agent.",
                },
            }
        },
    },
    {
        "name": "Prasugrel",
        "generic_name": "prasugrel",
        "drug_class": "Antiplatelet Agent",
        "description": "Antiplatelet agent, an alternative to clopidogrel not reliant on CYP2C19.",
        "pgx_info": {}
    },
    {
        "name": "Ticagrelor",
        "generic_name": "ticagrelor",
        "drug_class": "Antiplatelet Agent",
        "description": "Reversible P2Y12 inhibitor, an alternative to clopidogrel.",
        "pgx_info": {}
    },
    {
        "name": "Omeprazole",
        "generic_name": "omeprazole",
        "drug_class": "Proton Pump Inhibitor",
        "description": "PPI metabolized primarily by CYP2C19.",
        "pgx_info": {
            "CYP2C19": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Reduce dose due to higher exposure.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Increase dose or use an alternative PPI.",
                },
            }
        },
    },
    {
        "name": "Pantoprazole",
        "generic_name": "pantoprazole sodium",
        "drug_class": "Proton Pump Inhibitor",
        "description": "PPI metabolized by CYP2C19, but less dependent than omeprazole.",
        "pgx_info": {
            "CYP2C19": {
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Increase dose by up to 400% for some indications.",
                },
            }
        },
    },
    {
        "name": "Lansoprazole",
        "generic_name": "lansoprazole",
        "drug_class": "Proton Pump Inhibitor",
        "description": "PPI metabolized by CYP2C19.",
        "pgx_info": {
            "CYP2C19": {
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider increasing dose by 200-400%.",
                },
            }
        },
    },
    {
        "name": "Sertraline",
        "generic_name": "sertraline hydrochloride",
        "drug_class": "SSRI Antidepressant",
        "description": "SSRI partially metabolized by CYP2C19.",
        "pgx_info": {
            "CYP2C19": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider a 50% reduction of starting dose.",
                },
            }
        },
    },
    {
        "name": "Citalopram",
        "generic_name": "citalopram hydrobromide",
        "drug_class": "SSRI Antidepressant",
        "description": "SSRI metabolized by CYP2C19.",
        "pgx_info": {
            "CYP2C19": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Reduce dose by 50% or avoid. Max dose 20mg/day to prevent QT prolongation.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Monitor for lack of efficacy; consider alternative.",
                },
            }
        },
    },
    {
        "name": "Escitalopram",
        "generic_name": "escitalopram oxalate",
        "drug_class": "SSRI Antidepressant",
        "description": "SSRI metabolized by CYP2C19.",
        "pgx_info": {
            "CYP2C19": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Reduce starting dose by 50%.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider alternative not metabolized by CYP2C19 if inadequate response.",
                },
            }
        },
    },
    {
        "name": "Paroxetine",
        "generic_name": "paroxetine hydrochloride",
        "drug_class": "SSRI Antidepressant",
        "description": "SSRI metabolized heavily by CYP2D6 and a potent CYP2D6 inhibitor.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Consider 50% dose reduction. Monitor closely.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider alternative due to possible reduced efficacy.",
                },
            }
        },
    },
    {
        "name": "Fluvoxamine",
        "generic_name": "fluvoxamine maleate",
        "drug_class": "SSRI Antidepressant",
        "description": "SSRI partly cleared by CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider 25-50% dose reduction.",
                },
            }
        },
    },
    {
        "name": "Fluoxetine",
        "generic_name": "fluoxetine hydrochloride",
        "drug_class": "SSRI Antidepressant",
        "description": "SSRI and strong CYP2D6 inhibitor.",
        "pgx_info": {}
    },
    {
        "name": "Amitriptyline",
        "generic_name": "amitriptyline hydrochloride",
        "drug_class": "Tricyclic Antidepressant",
        "description": "TCA metabolized by CYP2C19 and CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Avoid amitriptyline due to potential for toxicity. If used, consider 50% dose reduction.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider alternative TCA.",
                },
            },
            "CYP2C19": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider 50% dose reduction.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Monitor for inadequate response or consider alternative.",
                },
            }
        },
    },
    {
        "name": "Nortriptyline",
        "generic_name": "nortriptyline hydrochloride",
        "drug_class": "Tricyclic Antidepressant",
        "description": "Active metabolite of amitriptyline, metabolized by CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Avoid nortriptyline or reduce dose by 50% with therapeutic drug monitoring.",
                },
            }
        },
    },
    {
        "name": "Warfarin",
        "generic_name": "warfarin sodium",
        "drug_class": "Anticoagulant",
        "description": "S-warfarin is primarily metabolized by CYP2C9.",
        "pgx_info": {
            "CYP2C9": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Lower initial dosage (reduce by 50-80%). Frequent INR monitoring.",
                },
                "intermediate_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Lower initial dosage.",
                },
            }
        },
    },
    {
        "name": "Celecoxib",
        "generic_name": "celecoxib",
        "drug_class": "NSAID (COX-2 Selective)",
        "description": "Majorly metabolized by CYP2C9.",
        "pgx_info": {
            "CYP2C9": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Initiate at 50% of lowest recommended dose or consider alternative not cleared by CYP2C9.",
                },
                "intermediate_metabolizer": {
                    "risk_level": "LOW",
                    "recommendation": "Use lowest effective dose.",
                },
            }
        },
    },
    {
        "name": "Ibuprofen",
        "generic_name": "ibuprofen",
        "drug_class": "NSAID",
        "description": "Metabolized by CYP2C9.",
        "pgx_info": {
            "CYP2C9": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Initiate therapy at lower doses. Use lowest effective dose.",
                },
            }
        },
    },
    {
        "name": "Meloxicam",
        "generic_name": "meloxicam",
        "drug_class": "NSAID",
        "description": "Metabolized partially by CYP2C9.",
        "pgx_info": {
            "CYP2C9": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider 50% dose reduction if extending treatment beyond a few days.",
                },
            }
        },
    },
    {
        "name": "Piroxicam",
        "generic_name": "piroxicam",
        "drug_class": "NSAID",
        "description": "NSAID extensively metabolized by CYP2C9.",
        "pgx_info": {
            "CYP2C9": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Avoid piroxicam due to very long half-life and severely reduced clearance.",
                },
            }
        },
    },
    {
        "name": "Simvastatin",
        "generic_name": "simvastatin",
        "drug_class": "Statin",
        "description": "Lipid-lowering statin metabolized by CYP3A4, SLCO1B1 transport.",
        "pgx_info": {
            "CYP3A4": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Avoid exceeding 20mg/day to reduce myopathy risk.",
                },
            },
            "SLCO1B1": {
                "decreased_function": {
                    "risk_level": "HIGH",
                    "recommendation": "Prescribe a lower dose or consider alternative statin (e.g., fluvastatin).",
                },
                "poor_function": {
                    "risk_level": "HIGH",
                    "recommendation": "High risk of myopathy. Avoid simvastatin.",
                }
            }
        },
    },
    {
        "name": "Atorvastatin",
        "generic_name": "atorvastatin calcium",
        "drug_class": "Statin",
        "description": "Statin moderately transported by SLCO1B1; CYP3A4 substrate.",
        "pgx_info": {
            "SLCO1B1": {
                "decreased_function": {
                    "risk_level": "MODERATE",
                    "recommendation": "Prescribe lower initial dose.",
                },
                "poor_function": {
                    "risk_level": "HIGH",
                    "recommendation": "Max dose 20mg daily.",
                }
            }
        },
    },
    {
        "name": "Rosuvastatin",
        "generic_name": "rosuvastatin calcium",
        "drug_class": "Statin",
        "description": "A potent statin with moderate reliance on SLCO1B1 transport.",
        "pgx_info": {
            "SLCO1B1": {
                "decreased_function": {
                    "risk_level": "MODERATE",
                    "recommendation": "Assess patient closely for statin myopathy.",
                },
                "poor_function": {
                    "risk_level": "HIGH",
                    "recommendation": "Max dose 20mg daily.",
                }
            }
        },
    },
    {
        "name": "Pravastatin",
        "generic_name": "pravastatin sodium",
        "drug_class": "Statin",
        "description": "Water-soluble statin.",
        "pgx_info": {}
    },
    {
        "name": "Fluorouracil (5-FU)",
        "generic_name": "fluorouracil",
        "drug_class": "Antineoplastic",
        "description": "Chemotherapy catabolized by DPYD.",
        "pgx_info": {
            "DPYD": {
                "poor_metabolizer": {
                    "risk_level": "CONTRAINDICATED",
                    "recommendation": "Avoid fluorouracil based regimens.",
                },
                "intermediate_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Reduce dose significantly.",
                },
            }
        },
    },
    {
        "name": "Capecitabine",
        "generic_name": "capecitabine",
        "drug_class": "Antineoplastic",
        "description": "Oral prodrug of 5-FU, catabolized by DPYD.",
        "pgx_info": {
            "DPYD": {
                "poor_metabolizer": {
                    "risk_level": "CONTRAINDICATED",
                    "recommendation": "Avoid capecitabine.",
                },
                "intermediate_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Reduce dose by at least 50%.",
                },
            }
        },
    },
    {
        "name": "Tamoxifen",
        "generic_name": "tamoxifen citrate",
        "drug_class": "SERM",
        "description": "Prodrug requiring CYP2D6-mediated activation.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Consider alternative endocrine therapy, e.g., aromatase inhibitors.",
                },
                "intermediate_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider use of an alternative or increase dose to 40 mg/day.",
                },
            }
        },
    },
    {
        "name": "Phenytoin",
        "generic_name": "phenytoin sodium",
        "drug_class": "Anticonvulsant",
        "description": "Anticonvulsant with potential for severe hypersensitivity.",
        "pgx_info": {
            "HLA-B": {
                "positive": {
                    "risk_level": "HIGH",
                    "recommendation": "Avoid phenytoin if alternative is available. Extremely high risk of Stevens-Johnson syndrome (SJS) and Toxic Epidermal Necrolysis (TEN) in patients with *15:02.",
                }
            },
            "CYP2C9": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Start with significantly reduced dose to prevent acute toxicity.",
                }
            }
        },
    },
    {
        "name": "Carbamazepine",
        "generic_name": "carbamazepine",
        "drug_class": "Anticonvulsant",
        "description": "Major risk of Stevens-Johnson syndrome in HLA-B*15:02 carriers.",
        "pgx_info": {
            "HLA-B": {
                "positive": {
                    "risk_level": "CONTRAINDICATED",
                    "recommendation": "Carbamazepine should not be used in patients testing positive for *15:02.",
                }
            }
        },
    },
    {
        "name": "Tacrolimus",
        "generic_name": "tacrolimus",
        "drug_class": "Immunosuppressant",
        "description": "Immunosuppressant metabolized by CYP3A5 and CYP3A4.",
        "pgx_info": {
            "CYP3A5": {
                "normal_metabolizer": {
                    "risk_level": "LOW",
                    "recommendation": "CYP3A5 expressers (*1 carriers) generally require higher doses to reach target trough concentrations compared to non-expressers.",
                }
            }
        },
    },
    {
        "name": "Venlafaxine",
        "generic_name": "venlafaxine hydrochloride",
        "drug_class": "SNRI Antidepressant",
        "description": "SNRI partly dependent on CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Consider dose reduction or alternative.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Monitor for lack of efficacy.",
                },
            }
        },
    },
    {
        "name": "Tetrabenazine",
        "generic_name": "tetrabenazine",
        "drug_class": "VMAT2 Inhibitor",
        "description": "Treats chorea in Huntington's disease.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Maximum recommended daily dose is 50 mg.",
                }
            }
        },
    },
    {
        "name": "Clozapine",
        "generic_name": "clozapine",
        "drug_class": "Atypical Antipsychotic",
        "description": "Antipsychotic largely independent of CYP2D6 but subject to complex metabolism.",
        "pgx_info": {}
    },
    {
        "name": "Aripiprazole",
        "generic_name": "aripiprazole",
        "drug_class": "Atypical Antipsychotic",
        "description": "Antipsychotic metabolized by CYP2D6 and CYP3A4.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Administer half of usual dose.",
                }
            }
        },
    },
    {
        "name": "Risperidone",
        "generic_name": "risperidone",
        "drug_class": "Atypical Antipsychotic",
        "description": "Antipsychotic cleared by CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Requires lower doses to prevent side effects.",
                }
            }
        },
    },
    {
        "name": "Haloperidol",
        "generic_name": "haloperidol",
        "drug_class": "Typical Antipsychotic",
        "description": "Older antipsychotic heavily dependent on CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Reduce dose by 50% due to EPS risk.",
                }
            }
        },
    },
    {
        "name": "Ondansetron",
        "generic_name": "ondansetron hydrochloride",
        "drug_class": "Antiemetic",
        "description": "5-HT3 receptor antagonist cleared by CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "May have decreased efficacy. Consider a different antiemetic (e.g., granisetron).",
                }
            }
        },
    },
    {
        "name": "Tropisetron",
        "generic_name": "tropisetron",
        "drug_class": "Antiemetic",
        "description": "Antiemetic similar to ondansetron.",
        "pgx_info": {
            "CYP2D6": {
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Decreased efficacy.",
                }
            }
        },
    },
    {
        "name": "Fentanyl",
        "generic_name": "fentanyl citrate",
        "drug_class": "Opioid Analgesic",
        "description": "Potent opioid metabolized by CYP3A4.",
        "pgx_info": {
            "CYP3A4": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Increased risk of fatal respiratory depression.",
                }
            }
        },
    },
    {
        "name": "Vortioxetine",
        "generic_name": "vortioxetine hydrobromide",
        "drug_class": "Antidepressant",
        "description": "Atypical antidepressant metabolized by CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Maximum recommended dose is 10 mg/day.",
                }
            }
        },
    },
    {
        "name": "Abacavir",
        "generic_name": "abacavir sulfate",
        "drug_class": "Antiretroviral",
        "description": "HIV medication strongly linked to severe hypersensitivity syndrome.",
        "pgx_info": {
            "HLA-B": {
                "positive": {
                    "risk_level": "CONTRAINDICATED",
                    "recommendation": "Abacavir is contraindicated in patients with HLA-B*57:01 allele.",
                }
            }
        },
    },
    {
        "name": "Allopurinol",
        "generic_name": "allopurinol",
        "drug_class": "Xanthine Oxidase Inhibitor",
        "description": "Gout medication.",
        "pgx_info": {
            "HLA-B": {
                "positive": {
                    "risk_level": "CONTRAINDICATED",
                    "recommendation": "Strongly associated with severe cutaneous adverse reactions centrally involving HLA-B*58:01.",
                }
            }
        },
    },
    {
        "name": "Azathioprine",
        "generic_name": "azathioprine",
        "drug_class": "Immunosuppressant",
        "description": "Used for autoimmune diseases and organ transplant. Activated and inactivated by multiple pathways including TPMT and NUDT15.",
        "pgx_info": {
            "TPMT": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Severe myelosuppression risk. Consider alternative non-thiopurine.",
                },
                "intermediate_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Start at 30-80% of normal dose.",
                }
            },
            "NUDT15": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Consider alternative.",
                }
            }
        },
    },
    {
        "name": "Mercaptopurine",
        "generic_name": "mercaptopurine",
        "drug_class": "Antineoplastic",
        "description": "Used heavily in acute lymphoblastic leukemia.",
        "pgx_info": {
            "TPMT": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Start at 10% of standard dose.",
                }
            },
            "NUDT15": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Start at much lower doses to avoid neutropenia.",
                }
            }
        },
    },
    {
        "name": "Thioguanine",
        "generic_name": "thioguanine",
        "drug_class": "Antineoplastic",
        "description": "Thiopurine drug used primarily in leukemia.",
        "pgx_info": {
            "TPMT": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Consider alternative agents or significantly dose reduce.",
                }
            }
        },
    },
    {
        "name": "Duloxetine",
        "generic_name": "duloxetine hydrochloride",
        "drug_class": "SNRI Antidepressant",
        "description": "Cleared via multiple pathways including CYP2D6 and CYP1A2.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "LOW",
                    "recommendation": "Moderately increased exposure but no significant dose adjustment guidelines from CPIC.",
                }
            }
        },
    },
    {
        "name": "Mirtazapine",
        "generic_name": "mirtazapine",
        "drug_class": "Atypical Antidepressant",
        "description": "Metabolized partly by CYP2D6.",
        "pgx_info": {}
    },
    {
        "name": "Propranolol",
        "generic_name": "propranolol hydrochloride",
        "drug_class": "Beta-Blocker",
        "description": "Non-selective beta blocker.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Increased risk of bradycardia and hypotension. Consider lower doses.",
                }
            }
        },
    },
    {
        "name": "Metoprolol",
        "generic_name": "metoprolol tartrate",
        "drug_class": "Beta-Blocker",
        "description": "Selective beta-1 blocker highly dependent on CYP2D6.",
        "pgx_info": {
            "CYP2D6": {
                "poor_metabolizer": {
                    "risk_level": "HIGH",
                    "recommendation": "Decrease starting dose by up to 75% to avoid profound bradycardia.",
                },
                "ultra_rapid_metabolizer": {
                    "risk_level": "MODERATE",
                    "recommendation": "Increase dose.",
                }
            }
        },
    },
]

SEED_PATIENTS = [
    {
        "first_name": "Sarah",
        "last_name": "Mitchell",
        "date_of_birth": date(1985, 3, 15),
        "medical_record_number": "MRN-2024-001",
        "sex": "FEMALE",
        "genetic_profile": {
            "CYP2D6": "*4/*4",
            "CYP2C19": "*1/*1",
            "CYP2C9": "*1/*1",
            "CYP3A4": "*1/*1",
            "DPYD": "*1/*1",
        },
    },
    {
        "first_name": "James",
        "last_name": "Rodriguez",
        "date_of_birth": date(1972, 8, 22),
        "medical_record_number": "MRN-2024-002",
        "sex": "MALE",
        "genetic_profile": {
            "CYP2D6": "*1/*1",
            "CYP2C19": "*2/*2",
            "CYP2C9": "*1/*3",
            "CYP3A4": "*1/*1",
            "DPYD": "*1/*1",
        },
    },
    {
        "first_name": "Emily",
        "last_name": "Chen",
        "date_of_birth": date(1990, 11, 8),
        "medical_record_number": "MRN-2024-003",
        "sex": "FEMALE",
        "genetic_profile": {
            "CYP2D6": "*1/*1",
            "CYP2C19": "*1/*1",
            "CYP2C9": "*1/*1",
            "CYP3A4": "*1/*22",
            "DPYD": "*1/*2A",
        },
    },
]

async def seed_database(db: AsyncSession) -> None:
    """Seed the database with initial data if tables are empty."""
    result = await db.execute(select(User).limit(1))
    if result.scalar_one_or_none():
        logger.info("Database already seeded, skipping.")
        return

    logger.info("Seeding database with initial data...")

    # Seed admin user
    admin = User(
        email="admin@refael.health",
        hashed_password=get_password_hash("refael2026"),
        full_name="Dr. Admin",
        role="ADMIN",
        is_active=True,
    )
    db.add(admin)

    # Seed genes
    for gene_data in SEED_GENES:
        db.add(Gene(**gene_data))

    # Seed drugs
    for drug_data in SEED_DRUGS:
        db.add(Drug(**drug_data))

    # Seed patients
    for patient_data in SEED_PATIENTS:
        db.add(Patient(**patient_data))

    await db.commit()
    logger.info(
        "Seeded: 1 admin user, %d genes, %d drugs, %d patients",
        len(SEED_GENES),
        len(SEED_DRUGS),
        len(SEED_PATIENTS),
    )
