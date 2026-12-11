"""Clarity epp configuration."""

# Genologics
baseuri = 'https://change_this_lims.uri'
username = 'change_this'
password = 'change_this'
api_timeout = 60

# Email settings
email = {
    'server': 'smtp.server.nl',
    'from': 'from@email.nl',
    'to_import_helix': [
        'to_1@mail.nl',
    ],
    'to_import_helix_sql': [
        'to_1@mail.nl',
    ],
    'to_import_glims': [
        'to_1@mail.nl',
    ],
    'to_sequencing_run_complete': [
        'to_1@mail.nl',
    ],
    'to_manager_review': [
        'to_1@mail.nl',
    ],
}


# Import samples: stoftestcode to workflow
stoftestcode_wes = 'NGS_025'
stoftestcode_wes_duplo = 'NGS_028'
stoftestcode_mip = 'NGS_027'
stoftestcode_research = 'NGS_023'
stoftestcode_srwgs = 'NGS_029'
stoftestcode_srwgs_duplo = 'NGS_031'

stoftestcode_workflow = {
    stoftestcode_wes: '1852',  # DEV Dx Exoom Magnis v2.1
    stoftestcode_wes_duplo: '1852',  # DEV Dx Exoom Magnis v2.1
    stoftestcode_mip: '1651',  # DEV Dx smMIP v1.2
    stoftestcode_srwgs: '2704',  # DEV Dx srWGS Callisto v2.1
    stoftestcode_srwgs_duplo: '2704',  # DEV Dx srWGS Callisto v2.1
}

# Import samples: protocol_description to workflow
protocol_description_workflow= {
    'DxExtern_versieVP_LP0002_srWGS': '2704',  # DEV Dx srWGS Callisto v2.1
}

# Update exome equivalent for certain indications
indications_exome_equivalent = {}  # UBA1 and PID09 vervallen

# Export meetw protocol steps WES
meetw_zui_wes_processes = [
    'Dx Sample registratie zuivering v1.1',
    'Dx Sample registratie zuivering v1.2',
    'Dx Hamilton uitvullen v1.1',
    'Dx Hamilton zuiveren v1.1',
    'Dx Zuiveren gDNA manueel v1.1',
    'Dx manueel gezuiverd placement v1.2',
    'Dx gDNA Normalisatie Caliper v1.1',
    'Dx Uitvullen en zuiveren (Fluent 480) v1.0',
    'Dx Uitvullen en zuiveren (Fluent 480) v1.1',
    'Dx Normaliseren (Fluent 480) v1.0',
    'Dx gDNA handmatige normalisatie WES v1.0',
    'Dx gDNA handmatige normalisatie WES v1.1',
]

meetw_sampleprep_wes_processes = [
    'Dx Fragmenteren v1.0',
    'Dx Library Prep & Target Enrichment Magnis v1.0',
    'Dx Library Prep & Target Enrichment Magnis v1.1',
]

meetw_seq_wes_processes = [
    'Dx Multiplexen Enrichment pools Magnis v1.0',
    'Dx Multiplexen sequence pool v1.2',
    'Dx Library pool denatureren en laden (NovaSeq) v1.3',
    'AUTOMATED - NovaSeq Run (NovaSeq 6000 v3.1)',
    'Dx QC controle Lab sequencen v1.1',
    'Dx NovaSeq QC controle Lab sequencen v1.3',
]

# Export meetw protocol steps srWGS
meetw_zui_srwgs_processes = [
    'Dx Sample registratie zuivering v1.1',
    'Dx Uitvullen en zuiveren (Fluent 480) v1.1',
    'Dx Normaliseren (Fluent 480) v1.0',
    'Dx gDNA handmatige normalisatie srWGS v1.0',
]

meetw_sampleprep_srwgs_processes = [
    'Dx Library Prep Callisto v1.0',
]

meetw_seq_srwgs_processes = [
    'Dx Multiplexen Callisto v1.0',
    'Dx Multiplexen sequence pool v1.2',
    'Dx Library pool denatureren en laden (NovaSeq) v1.3',
    'AUTOMATED - NovaSeq Run (NovaSeq 6000 v3.1)',
    'Dx Library pool denatureren en laden (NovaSeqXPlus) v1.0',
    'Dx NovaSeqXPlus Run v1.0',
    'Dx QC controle Lab sequencen v1.1',
    'Dx NovaSeq QC controle Lab sequencen v1.3',
]

# Export meetw protocol steps MIP
meetw_libprep_mip_processes = [
    'Dx Sample registratie v1.0',
    'Dx Hamilton uitvullen v1.1',
    'Dx gDNA Normalisatie Caliper v1.1',
    'Dx gDNA handmatige normalisatie v1.0',
    'Dx Capture v1.0',
    'Dx Exonuclease behandeling v1.0',
    'Dx PCR na exonuclease behandeling v1.0',
    'Dx smMIP multiplexen & BBSS sequence pool v1.0',
]

meetw_seq_mip_processes = [
    'Dx smMIP sequence pool verdunning v1.0',
    'Dx Library pool denatureren en laden (Nextseq) v1.1',
    'Dx NextSeq Run v1.1',
    'Dx QC controle Lab sequencen v1.1',
]

# Sequencer types
sequence_process_types = [
    'Dx NextSeq Run v1.0', 'Dx NextSeq Run v1.1',
    'Dx Automated NovaSeq Run (standaard) v1.0', 'Dx Automated NovaSeq Run (standaard) v1.1',
    'AUTOMATED - NovaSeq Run (NovaSeq 6000 v3.1)',
    'Dx NovaSeqXPlus Run v1.0'
]

# BCLConvert conversion settings
sequencer_conversion_settings = {
    # Orientation options: F=forward or RC=reverse complement
    # https://knowledge.illumina.com/software/general/software-general-reference_material-list/000001800
    'Dx Library pool denatureren en laden (NovaSeq) v1.3': {
        'index_2_conversion_orientation': 'RC',
        'instrument_platform': 'NovaSeq',
        'index_orientation': 'Forward',
        'software_version': '4.1.7',
        'fastq_compression_format': 'gzip',
    },
    'Dx Library pool denatureren en laden (NovaSeqXPlus) v1.0': {
        'index_2_conversion_orientation': 'F',
        'instrument_platform': 'NovaSeqXSeries',
        'index_orientation': 'Forward',
        'software_version': '4.1.7',
        'fastq_compression_format': 'gzip',
    },
    'Dx Library pool denatureren en laden (NovaSeqXPlus) v1.1': {
        'index_2_conversion_orientation': 'F',
        'instrument_platform': 'NovaSeqXSeries',
        'index_orientation': 'Forward',
        'software_version': '4.1.7',
        'fastq_compression_format': 'gzip',
    },
}
sample_conversion_settings = {
    'default': {
        'project': 'unknown',
        'split_project': False,
        'umi_len': [0, 0],
    },
    'elidS34226467': {
        'project': 'CREv4',
        'split_project': True,
        'umi_len': [5, 5],
    },
    'elidS31285117': {
        'project': 'SSv7',
        'split_project': True,
        'umi_len': [5, 5],
    },
    'versieVP_LP0002': {
        'project': 'srWGS',
        'split_project': False,
        'umi_len': [0, 0],
    },
}

# Post sequencing workflow
sequencing_workflow = '2454'  # DEV Dx Illumina Sequencing v2.0
post_sequencing_workflow = '1204'  # DEV Dx Bioinformatica analyses v1.1
post_sequencing_workflow_srwgs = '2603'  # DEV Dx srWGS Bioinformatica analyses v1.1
post_bioinf_workflow_wes = '1803'  # DEV Dx NGS WES onderzoeken afronden v2.0
post_bioinf_workflow_srwgs = '2306'  # DEV Dx NGS srWGS Onderzoeken Afronden v1.0

# Research Onderzoeksindicatie
research_onderzoeksindicatie_project = {
    'PD-GRID': 'knoers_grid'
}

# Fragment length
fragment_length = {
    'Exoom.analy_IL_versieVP_LP0002_srWGS': 600,
    'Genp.analy_IL_versieVP_LP0002_srWGS': 600,
    'SingleGeneAnaly_IL_versieVP_LP0002_srWGS': 600,
    'DxExtern_versieVP_LP0002_srWGS': 600,
    'SingleGeneAnaly_IL_versieVP_LP0002_srWGS_Gericht': 600,
    'default': '',
}

# Bioinformatics QC requirements
bioinformatics_qc_requirements_srWGS = {
    'Coverage': 30,
    'CCU_parent': 0.5,
    'CCU_child': 0.3,
    'Contamination': 0.04,
    'Autosome_callability': 95,
}

# Volumes per lane (uL)
flowcell_volumes = {
    '1.5B': {'sample_ul': 34, 'phix_ul': 1, 'naoh_ul': 8.5, 'preload_ul': 127.5},
    '10B': {'sample_ul': 34, 'phix_ul': 1, 'naoh_ul': 8.5, 'preload_ul': 127.5},
    '25B': {'sample_ul': 56, 'phix_ul': 1.6, 'naoh_ul': 14.0, 'preload_ul': 210.0},
}

# Number of clusters/sample
clusters_per_sample = 4.5

# PG import
external_urgency_pg = True
protocolcode_pg = 'Extern_SRWGS_001'
protocoldescription_pg = 'DxExtern_versieVP_LP0002_srWGS'
exoomequivalent_pg = 1
clusters_per_sample_pg = 4.5

# Non DX indications via Dx srWGS Callisto v2.0 flow
lpsrwgsindicaties = ["PG", "DxVal", "DxExternDx"]

# Non external project applications for clarity_epp.py export manual sequence_pools
non_external_applications = ["DX", "FG", "DxVal", "DxExternDx"]

# Concentration limits (<=) for Dx norm. manueel udf based on type of measurement
manual_normalization_concentration_limits = {
    'Fluorescentiemeter': 37.7,
    'Spectrofotometer': 75.4
}

# Concentration limits (<=) for Dx norm. manueel udf for Qubit and Tecan QC steps
manual_normalization_concentration_limit_qubit = 37.7
manual_normalization_concentration_limit_tecan = 37.7
