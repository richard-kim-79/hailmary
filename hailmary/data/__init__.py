"""
143 Mitochondrial proteins detectable on Olink Explore 3k platform.

MitoCarta 3.0 × Olink intersection with submitochondrial compartment and
OXPHOS complex annotations.
"""

# submito compartments
MATRIX = "Matrix"
MIM = "MIM"
IMS = "IMS"
MOM = "MOM"
MEMBRANE = "Membrane"
UNKNOWN = "unknown"

# Label constants
COMPLEX_I = "CI"
COMPLEX_II = "CII"
COMPLEX_III = "CIII"
COMPLEX_IV = "CIV"
COMPLEX_V = "CV"

PROTEIN_PANEL = [
    # (gene_symbol, uniprot, submito, oxphos_complex, description)
    # ── Complex I ──
    ("NDUFA5", "Q16718", MIM, COMPLEX_I, "Complex I subunit, matrix arm"),
    ("NDUFB7", "P17568", MIM, COMPLEX_I, "Complex I membrane arm, metformin target (mAge)"),
    ("NDUFS6", "O75380", MIM, COMPLEX_I, "Complex I Fe-S cluster, metformin target (mAge)"),

    # ── Complex II ──
    ("SDHB", "P21912", MIM, COMPLEX_II, "Complex II Fe-S subunit, TCA-ETC link"),

    # ── Complex IV ──
    ("COX5B", "P10606", MIM, COMPLEX_IV, "Cytochrome c oxidase subunit 5B"),
    ("COX6B1", "P14854", MIM, COMPLEX_IV, "Cytochrome c oxidase subunit 6B1"),

    # ── Complex V ──
    ("ATP5F1D", "P30049", MIM, COMPLEX_V, "ATP synthase F1 delta subunit"),
    ("ATP5IF1", "Q9UII2", MATRIX, COMPLEX_V, "ATP synthase inhibitor factor 1"),
    ("ATP5PO", "P48047", MIM, COMPLEX_V, "ATP synthase O subunit"),

    # ── CoQ biosynthesis ──
    ("COQ7", "Q99807", MIM, "", "Coenzyme Q biosynthesis"),

    # ── TCA Cycle ──
    ("FH", "P07954", MATRIX, "", "Fumarate hydratase, TCA cycle"),
    ("ACO1", "P21399", MATRIX, "", "Aconitase 1, TCA cycle (cytosolic/mito)"),

    # ── Fatty Acid Oxidation ──
    ("ACADM", "P11310", MATRIX, "", "MCAD, fatty acid β-oxidation"),
    ("HADH", "Q16836", MATRIX, "", "Hydroxyacyl-CoA dehydrogenase, FAO"),
    ("ACADSB", "P45954", MATRIX, "", "SCAD, branched-chain FAO"),
    ("ECHS1", "P30084", MATRIX, "", "Enoyl-CoA hydratase, FAO"),
    ("ECI2", "O75521", MATRIX, "", "Enoyl-CoA isomerase, FAO"),
    ("DECR1", "Q16698", MATRIX, "", "2,4-dienoyl-CoA reductase, FAO"),
    ("HMGCL", "P35914", MATRIX, "", "Ketogenesis (HMG-CoA lyase)"),
    ("OXCT1", "P55809", MATRIX, "", "SCOT, ketone body utilization"),
    ("IVD", "P26440", MATRIX, "", "Isovaleryl-CoA dehydrogenase, BCAA"),
    ("BCAT2", "O15382", MATRIX, "", "BCAA transaminase"),
    ("ACAA1", "P09110", UNKNOWN, "", "3-ketoacyl-CoA thiolase, peroxisomal/FAO"),
    ("ECHDC3", "Q96DC8", MATRIX, "", "Enoyl-CoA hydratase domain"),
    ("MECR", "Q9BV79", MATRIX, "", "Mitochondrial enoyl-CoA reductase"),

    # ── Amino Acid & Nitrogen Metabolism ──
    ("GLUD1", "P00367", MATRIX, "", "Glutamate dehydrogenase"),
    ("GLS", "O94925", MATRIX, "", "Glutaminase, kidney isoform"),
    ("GOT2", "P00505", MATRIX, "", "GOT2, aspartate aminotransferase"),
    ("ARG2", "P78540", MATRIX, "", "Arginase 2, urea cycle"),
    ("ALDH2", "P05091", MATRIX, "", "Aldehyde dehydrogenase, alcohol metabolism"),
    ("ALDH5A1", "P51649", MATRIX, "", "Succinate semialdehyde dehydrogenase"),
    ("MCEE", "Q96PE7", MATRIX, "", "Methylmalonyl-CoA epimerase"),
    ("MMUT", "P22033", MATRIX, "", "Methylmalonyl-CoA mutase, B12-dependent"),
    ("PDP1", "Q9P0J1", MIM, "", "Pyruvate dehydrogenase phosphatase"),
    ("PLPBP", "O94903", MATRIX, "", "PLP-dependent protein, epilepsy"),

    # ── One-Carbon / Folate ──
    ("MTHFD2", "P13995", MATRIX, "", "Methylenetetrahydrofolate dehydrogenase"),
    ("DHODH", "Q02127", MIM, "", "Dihydroorotate dehydrogenase, pyrimidine"),

    # ── Antioxidant / Redox ──
    ("SOD2", "P04179", MATRIX, "", "Mn-SOD, mitochondrial ROS defense"),
    ("SOD1", "P00441", IMS, "", "Cu/Zn-SOD, IMS ROS defense"),
    ("CAT", "P04040", IMS, "", "Catalase, H2O2 decomposition"),
    ("PRDX3", "P30048", MATRIX, "", "Peroxiredoxin 3, mito H2O2 scavenger"),
    ("PRDX5", "P30044", MATRIX, "", "Peroxiredoxin 5"),
    ("PRDX2", "P32119", UNKNOWN, "", "Peroxiredoxin 2"),
    ("PRDX6", "P30041", UNKNOWN, "", "Peroxiredoxin 6"),
    ("GSR", "P00390", MATRIX, "", "Glutathione reductase"),
    ("GLRX5", "Q86SX6", MATRIX, "", "Glutaredoxin 5, Fe-S cluster biogenesis"),
    ("TXNRD1", "Q16881", UNKNOWN, "", "Thioredoxin reductase 1"),
    ("MSRA", "Q9UJ68", MATRIX, "", "Methionine sulfoxide reductase A"),

    # ── Mito Quality Control & Protease ──
    ("LONP1", "P36776", MATRIX, "", "Lon protease, matrix protein quality"),
    ("CLPP", "Q16740", MATRIX, "", "Caseinolytic protease, mitochondrial"),
    ("HTRA2", "O43464", MIM, "", "HtrA2/Omi, IMS protease, apoptosis"),
    ("LAP3", "P28838", MATRIX, "", "Leucine aminopeptidase 3"),
    ("NME3", "Q13232", MOM, "", "NME3, nucleoside diphosphate kinase"),

    # ── Apoptosis & Mitophagy ──
    ("BAX", "Q07812", MOM, "", "BAX, pro-apoptotic, MOMP"),
    ("BCL2", "P10415", MOM, "", "BCL2, anti-apoptotic"),
    ("BCL2L1", "Q07817", MOM, "", "BCL-XL, anti-apoptotic"),
    ("BCL2L11", "O43521", MOM, "", "BIM, pro-apoptotic BH3-only"),
    ("BID", "P55957", MOM, "", "BH3-interacting domain death agonist"),
    ("BNIP3L", "O60238", MOM, "", "NIX, mitophagy receptor"),
    ("CASP3", "P42574", IMS, "", "Caspase-3, executioner"),
    ("CASP8", "Q14790", MOM, "", "Caspase-8, initiator (extrinsic)"),
    ("CASP9", "P55211", IMS, "", "Caspase-9, initiator (intrinsic/mito)"),
    ("DIABLO", "Q9NR28", IMS, "", "Smac/DIABLO, IAP antagonist"),
    ("BOLA1", "Q9Y3E2", MATRIX, "", "BolA-like, Fe-S cluster"),
    ("C1QBP", "Q07021", MATRIX, "", "Complement 1q binding protein, apoptosis"),

    # ── Mito Dynamics & Contact Sites ──
    ("FIS1", "Q9Y3D6", MOM, "", "Mitochondrial fission 1 protein"),
    ("IMMT", "Q16891", MIM, "", "MIC60, MICOS complex, cristae junction"),
    ("STOML2", "Q9UJZ1", MIM, "", "Stomatin-like 2, cristae organization"),
    ("MAVS", "Q7Z434", MOM, "", "MAVS, antiviral signaling platform"),
    ("EFHD1", "Q9BUP0", MIM, "", "EF-hand domain, mito-Ca2+ signaling"),
    ("CHCHD6", "Q9BRQ6", MIM, "", "CHCHD6, MICOS complex"),
    ("CHCHD10", "Q8WYQ3", IMS, "", "CHCHD10, cristae maintenance, ALS-FTD"),

    # ── MOM / MIM Transporters ──
    ("TOMM20", "Q15388", MOM, "", "TOM complex, protein import receptor"),
    ("TIMM10", "P62072", MIM, "", "TIM complex, IMS import"),
    ("TIMM8A", "O60220", MIM, "", "TIM8, deafness-dystonia syndrome"),
    ("LETM1", "O95202", MIM, "", "Letm1, mito Ca2+/H+ exchanger"),
    ("ACSL1", "P33121", MOM, "", "Long-chain fatty acid-CoA ligase"),
    ("SCP2", "P22307", MIM, "", "Sterol carrier protein 2"),
    ("VDAC1", "P21796", MOM, "", "VDAC1, outer membrane porine"),

    # ── Mito Import / Sorting ──
    ("PARK7", "Q99497", MOM, "", "DJ-1, oxidative stress sensor, Parkinson"),
    ("GFER", "P55789", IMS, "", "GFER, disulfide relay, IMS import"),
    ("DNLZ", "Q5SXM8", MATRIX, "", "DNL-type zinc finger protein"),
    ("HEBP1", "Q9NRV9", IMS, "", "Heme binding protein 1"),
    ("TRIAP1", "O43715", IMS, "", "TP53-regulated inhibitor of apoptosis"),

    # ── Fe-S Cluster Biogenesis ──
    ("FXN", "Q16595", MATRIX, "", "Frataxin, Fe-S assembly, Friedreich ataxia"),
    ("FDX1", "P10109", MATRIX, "", "Adrenodoxin, Fe-S electron transfer"),
    ("FDX2", "Q6P4F2", MATRIX, "", "Ferredoxin 2, Fe-S biogenesis"),
    ("NFU1", "Q9UMS0", MATRIX, "", "NFU1, Fe-S cluster transfer"),
    ("NFS1", "Q9Y697", MATRIX, "", "Cysteine desulfurase, Fe-S biogenesis"),
    ("ISCU", "Q9H1K1", MATRIX, "", "Fe-S cluster scaffold"),

    # ── Heme & Porphyrin ──
    ("CPOX", "P36551", MIM, "", "Coproporphyrinogen oxidase, heme"),

    # ── Nucleotide Metabolism ──
    ("AK2", "P54819", IMS, "", "Adenylate kinase 2, energy sensing"),
    ("GUK1", "Q16774", MATRIX, "", "Guanylate kinase 1"),
    ("DTYMK", "P23919", MATRIX, "", "Thymidylate kinase"),
    ("DUT", "P33316", MATRIX, "", "dUTP pyrophosphatase"),
    ("NUDT2", "P50583", MATRIX, "", "Nudix hydrolase 2, Ap4A"),
    ("NUDT5", "Q9UKK9", UNKNOWN, "", "Nudix hydrolase 5"),
    ("ACOT13", "Q9NPJ3", MATRIX, "", "Acyl-CoA thioesterase 13"),
    ("RIDA", "P52758", MATRIX, "", "Reactive intermediate imine deaminase"),

    # ── Mito Translation & Gene Expression ──
    ("MRPL24", "Q96A35", MATRIX, "", "Mitoribosomal protein L24"),
    ("MRPL28", "Q13084", MATRIX, "", "Mitoribosomal protein L28"),
    ("MRPL46", "Q9H2W6", MATRIX, "", "Mitoribosomal protein L46"),
    ("MRPL52", "Q86TS9", MATRIX, "", "Mitoribosomal protein L52"),
    ("MRPL58", "Q14197", MATRIX, "", "ICT1, mitoribosomal, translation rescue"),
    ("MRPS16", "Q9Y3D3", MATRIX, "", "Mitoribosomal protein S16"),
    ("MTIF3", "Q9H2K0", MATRIX, "", "Mitochondrial translation initiation factor 3"),
    ("GRSF1", "Q12849", MATRIX, "", "G-rich RNA binding, mito RNA processing"),
    ("SLIRP", "Q9GZT3", MATRIX, "", "SRA stem-loop interacting, mito RNA"),
    ("PNPT1", "Q8TCS8", MATRIX, "", "PNPase, mito RNA degradation"),
    ("REXO2", "Q9Y3B8", MATRIX, "", "RNA exonuclease 2"),
    ("TOP1MT", "Q969P6", MATRIX, "", "Topoisomerase I, mtDNA topology"),
    ("SSBP1", "Q04837", MATRIX, "", "mtSSB, mtDNA replication"),
    ("GRPEL1", "Q9HAV7", MATRIX, "", "GrpE, mito protein import chaperone"),

    # ── Chaperones & Folding ──
    ("HSPD1", "P10809", MATRIX, "", "HSP60, mito chaperonin"),
    ("HSPE1", "P61604", MATRIX, "", "HSP10, co-chaperonin"),
    ("HSPA9", "P38646", MATRIX, "", "GRP75/mortalin, mt-HSP70"),
    ("PPIF", "P30405", MATRIX, "", "Cyclophilin D, mPTP regulator"),
    ("TRAP1", "Q12931", MATRIX, "", "TNF receptor-associated protein 1"),

    # ── Redox Regulation (additional) ──
    ("GLOD4", "Q9HC38", MATRIX, "", "Glyoxalase domain-containing 4"),
    ("GADD45GIP1", "Q8TAE8", MATRIX, "", "Gadd45 interacting, mito stress"),
    ("NIT1", "Q86X76", MATRIX, "", "Nitrilase 1, deamidase"),
    ("NIT2", "Q9NQR4", UNKNOWN, "", "Nitrilase 2"),
    ("GRHPR", "Q9UBQ7", MATRIX, "", "Glyoxylate/hydroxypyruvate reductase"),
    ("DCXR", "Q7Z4W1", MATRIX, "", "Dicarbonyl reductase, ketone metabolism"),
    ("TST", "Q16762", MATRIX, "", "Thiosulfate sulfurtransferase, Rhodanese"),
    ("SUOX", "P51687", IMS, "", "Sulfite oxidase"),
    ("HSDL2", "Q6YN16", MATRIX, "", "Hydroxysteroid dehydrogenase-like 2"),
    ("PTGES2", "Q9H7Z7", MIM, "", "Prostaglandin E synthase 2"),
    ("DBI", "P07108", UNKNOWN, "", "Diazepam binding inhibitor, Acyl-CoA"),
    ("EPHX2", "P34913", UNKNOWN, "", "Epoxide hydrolase 2, lipid signaling"),
    ("FABP1", "P07148", UNKNOWN, "", "Fatty acid binding protein 1, liver"),
    ("AKR1B10", "O60218", UNKNOWN, "", "Aldo-keto reductase, detoxification"),
    ("APEX1", "P27695", MATRIX, "", "AP endonuclease, DNA repair"),
    ("UNG", "P13051", MATRIX, "", "Uracil DNA glycosylase, mtDNA repair"),
    ("C2ORF69", "Q8N8R5", MATRIX, "", "Mitochondrial protein, function unknown"),
    ("CMC1", "Q7Z7K0", IMS, "", "COX assembly, Cu metabolism"),
    ("COMT", "P21964", MEMBRANE, "", "Catechol-O-methyltransferase"),
    ("CYP24A1", "Q07973", MIM, "", "Vitamin D 24-hydroxylase"),
    ("SIRT5", "Q9NXA8", MATRIX, "", "Sirtuin 5, desuccinylase, mito metabolism"),
    ("PLSCR3", "Q9NRY6", MIM, "", "Phospholipid scramblase 3"),
    ("RTN4IP1", "Q8WWV3", MATRIX, "", "Reticulon-4-interacting, mito dynamics"),
    ("SNAP29", "O95721", IMS, "", "Synaptosomal-associated protein 29"),
    ("TDRKH", "Q9Y2W6", MEMBRANE, "", "Tudor domain, piRNA processing"),
    ("ARMCX2", "Q7L311", MEMBRANE, "", "Armadillo repeat, mito function"),
    ("METAP1D", "Q6UB28", MATRIX, "", "Mito methionine aminopeptidase"),
    ("NGRN", "Q9NPE2", MATRIX, "", "Neugrin, mito translation"),
    ("HAGH", "Q16775", MATRIX, "", "Hydroxyacylglutathione hydrolase"),
    ("QDPR", "P09417", MATRIX, "", "Quinoid dihydropteridine reductase"),
    ("LACTB2", "Q53H82", MATRIX, "", "Lactamase beta 2"),
    ("ACP6", "Q9NPH0", IMS, "", "Acid phosphatase 6, lysophosphatidic acid"),
    ("CA5A", "P35218", MATRIX, "", "Carbonic anhydrase 5A, mito"),
    ("AIFM1", "O95831", MIM, "", "Apoptosis-inducing factor, mito"),
]

# ── Functional Subsystems ──
SUBSYSTEM_CLOCKS = {
    "Complex_I": {g for g, _, _, c, _ in PROTEIN_PANEL if c == COMPLEX_I},
    "Complex_IV": {g for g, _, _, c, _ in PROTEIN_PANEL if c == COMPLEX_IV},
    "Complex_V": {g for g, _, _, c, _ in PROTEIN_PANEL if c == COMPLEX_V},
    "OXPHOS": {g for g, _, _, c, _ in PROTEIN_PANEL if c and c != ""},
    "TCA_FAO_Metabolism": {"FH", "ACADM", "HADH", "HMGCL", "OXCT1",
                           "IVD", "BCAT2", "DECR1", "ECHS1", "ECI2"},
    "Redox_Antioxidant": {"SOD2", "SOD1", "CAT", "PRDX3", "PRDX5",
                          "GSR", "GLRX5", "TXNRD1"},
    "Mito_Quality_Control": {"LONP1", "CLPP", "HTRA2", "LAP3"},
    "Apoptosis_Mitophagy": {"BAX", "BCL2", "BCL2L1", "BID", "BNIP3L",
                            "DIABLO", "CASP3", "CASP9", "PARK7",
                            "FIS1", "MAVS"},
    "FeS_Heme": {"FXN", "FDX1", "FDX2", "NFU1", "CPOX"},
    "Mito_Gene_Expression": {"MRPL24", "MRPL28", "MRPS16", "MTIF3",
                             "GRSF1", "PNPT1", "SSBP1", "TOP1MT"},
}

# ── Convenience Lookup ──
PANEL_BY_GENE = {g: {"uniprot": u, "submito": s, "oxphos": c, "desc": d}
                 for g, u, s, c, d in PROTEIN_PANEL}

ALL_GENES = sorted(list(set(g for g, _, _, _, _ in PROTEIN_PANEL)))

# Subset for core clock (mAge-style: well-expressed, informative)
CORE_GENES = [
    "NDUFB7", "NDUFS6", "NDUFA5",  # Complex I
    "SDHB",                           # Complex II
    "COX5B", "COX6B1",               # Complex IV
    "ATP5F1D", "ATP5PO",             # Complex V
    "SOD2", "CAT", "PRDX3",          # Antioxidant
    "FH", "ACADM", "HADH",           # Metabolism
    "LONP1", "CLPP", "HTRA2",        # Mito QC
    "BAX", "BCL2L1", "BNIP3L",       # Apoptosis/mitophagy
    "PARK7", "FXN", "ALDH2",         # Stress/signaling
    "SIRT5", "PPIF",                  # Regulation
    "TOMM20", "GLRX5", "HMGCL",      # Transport/assembly
]
