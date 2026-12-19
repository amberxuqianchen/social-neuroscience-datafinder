# Journal scan and candidate review

The [search configuration](mesh_keywords.json) holds the journal aliases. This table records the 23 requested titles for future scans. Counts are unique Consensus records across all searches matching each journal by metadata. Zero means no matches returned in this sample. It says nothing about the journal's holdings.

| Journal | Dedicated query returned results | Matches across searches |
| --- | --- | ---: |
| Scientific Data | Yes | 27 |
| SCAN (Social Cognitive and Affective Neuroscience) | Yes | 9 |
| Social Neuroscience | Yes | 2 |
| NeuroImage | Yes | 13 |
| Imaging Neuroscience | Yes | 4 |
| Human Brain Mapping | Yes | 2 |
| Journal of Neuroscience | Yes | 0 |
| Journal of Cognitive Neuroscience | Yes | 0 |
| European Journal of Neuroscience | Yes | 0 |
| Nature Communications | Yes | 0 |
| Nature Human Behaviour | Yes | 0 |
| Nature Neuroscience | Yes | 1 |
| Cerebral Cortex | Yes | 0 |
| Cortex | Yes | 1 |
| Nature | Yes | 0 |
| Science | Yes | 0 |
| Science Advances | Yes | 0 |
| PNAS (Proceedings of the National Academy of Sciences) | Yes | 2 |
| Communications Psychology | Yes | 0 |
| Communications Biology | Yes | 2 |
| eLife | No | 3 |
| Frontiers in Human Neuroscience | No | 5 |
| Molecular Psychiatry | No | 0 |

## Scope and limits

Consensus searches used the first configured journal alias in quotes followed by `shared open dataset social interaction emotion face perception empathy fMRI EEG hyperscanning papers:50`. An additional search used `Scientific Data open dataset social interaction face emotion fMRI EEG papers:50`. No year filter. The service ranks by relevance and does not enforce journal names as filters. The 21 successful searches returned 1,050 hits, 154 distinct record IDs and 71 matches across 12 requested journals. Usage limits interrupted the last three dedicated searches. Full text was unavailable on this plan. The local [prior review queue](mesh_review.csv) provides leads only.

## Access decisions for the nine Scientific Data candidates

The evidence below combines indexed abstracts and reviewer observations from the linked publication and repository pages. The cloud proxy blocked independent access to those pages, OpenNeuro documentation (`docs.openneuro.org`), and title-specific DataCite searches for candidates 3–9. No affirmations were accepted and no dataset downloads were tested. Five additions meet the public-access criterion. Three OpenNeuro releases have download affirmations. The two Figshare deposits form one collection. One OSF project covers several cohorts. One candidate is excluded for restricted access and three await verification. Public access here describes the release and its stated terms. A visible download button alone does not establish public data access.

### 1. Visual touch perception

Added as [visual-touch-eeg](../data/datasets/visual-touch-eeg.json). The reviewer traced the [article](https://www.nature.com/articles/s41597-026-06714-5) to [OpenNeuro ds005662 v1.0.3](https://doi.org/10.18112/openneuro.ds005662.v1.0.3) for raw and preprocessed EEG and questionnaires. The public repository text provided by the reviewer confirms the dataset-specific CC0 license, six matching authors, a single session, 80 participant folders, derivatives and phenotype directories. The 2025 snapshot precedes the 2026 paper. The public listing shows 175 files (107.81 GB). The reviewer provided the following download banner for v1.0.3. Nobody accepted it or tested a download during this review. The [OSF materials](https://osf.io/jvkqa/) describe the stimulus videos and validation data, separate from the EEG release. No DOI or accession overlap. The existing social-touch record covers fNIRS in 47 dyads, a different experiment.

> By clicking ‘I Agree’, I affirm that I have the appropriate institutional permissions to receive de-identified data for secondary data analysis, and that neither I nor my collaborators will attempt to reidentify individuals whose data are contained in downloads from OpenNeuro. Further, if for any reason the identity of participants contained in downloads from OpenNeuro become known to me I will make no effort to recontact such participants and will provide immediate notice to OpenNeuro staff.

Participants watched direct and object-mediated hand contact. Self-reports cover empathy, perspective-taking and vicarious touch. Sample reported in the paper — 80. Sophie Smit et al. (2026). [A comprehensive EEG dataset for investigating visual touch perception](https://consensus.app/papers/smit-ramírezharo-a-comprehensive-eeg-dataset-for-investigating/w:17d3af06-9017-468e-a3fb-008f7b44deb5/).

### 2. Dense Amygdala

Added as [dense-amygdala](../data/datasets/dense-amygdala.json). The reviewer confirmed CC0 in the [article](https://www.nature.com/articles/s41597-026-07065-x) and on [OpenNeuro ds006947 v1.0.1](https://openneuro.org/datasets/ds006947/versions/1.0.1), with matching authors, public BIDS file listing and download control. The banner requires affirmations about institutional permission and non-reidentification. No account was needed to view files. No DOI or accession match in the original 96 entries. The Grand Budapest Hotel study (25 participants) and studyforrest (20 in the core 7 T study) share stimuli only as far as the records show. Caltech Conte shares an author but uses other films and a sample of 117. Repeated scans alone were not classified as longitudinal follow-up.

Three people watched four films during partial-brain fMRI. The release also includes a face–object task and pupil measurements. Sample reported in the paper — 3. J. Michael Tyszka et al. (2026). [“Dense Amygdala”: Extensive Complex-valued Functional MRI of the Ventral and Medial Temporal Lobe during Passive Movie Watching in Three Individuals](https://consensus.app/papers/tyszka-diamandis-“dense-amygdala”-extensive-complexvalued/w:d7cc7fe2-c75e-4cc1-9862-4369088ce3fe/).

### 3. EmoEEG-MC

Added once as [emoeeg-mc](../data/datasets/emoeeg-mc.json). The reviewer checked the [paper’s Data Records section](https://www.nature.com/articles/s41597-025-05349-2), which describes the same public dataset on [ScienceDB](https://doi.org/10.57760/sciencedb.14025) and [OpenNeuro](https://doi.org/10.18112/openneuro.ds005540.v1.0.7). The reviewer saw the matching title and authors, 60 participants, EEG and behavioral modalities, BIDS participant and stimulus folders, a Download tab and CC0 on the [OpenNeuro v1.0.7 listing](https://openneuro.org/datasets/ds005540/versions/1.0.7) without signing in. The download banner quoted under Visual Touch applies here as well. No affirmation was accepted and no download was tested. CC0 was confirmed for OpenNeuro only. The cloud proxy returned HTTP 403 for Nature, OpenNeuro, the ScienceDB DOI resolver and DataCite.

The preceding 98 records contained no match for ds005540, the ScienceDB DOI, the article DOI, the normalized title or the acronym. None listed a sample of 60. The ten full author names had no exact match in the available metadata. The initials Li Z and Wang S also occur in CIRE (38 participants, speech intention) and SMN4Lang (12 participants, language processing), respectively. These abbreviated names do not establish author identity or a shared cohort. No catalog evidence indicated a duplicate study. Individual participant overlap cannot be determined from aggregate metadata.

Participants watched videos and imagined emotional experiences. Recordings cover seven emotional categories in both contexts. Sample reported in the paper — 60. Xin Xu et al. (2025). [A Multi-Context Emotional EEG Dataset for Cross-Context Emotion Decoding](https://consensus.app/papers/xu-shen-a-multicontext-emotional-eeg-dataset-for/w:9c8e197d-6a07-4c93-a4f6-c32dec910908/).

### 4. EAV · Conversational emotion

**Excluded — restricted files.** The reviewer checked the [Scientific Data paper](https://www.nature.com/articles/s41597-024-03838-4), which points to Zenodo under a data usage agreement. Both the [cited record 10205702](https://zenodo.org/records/10205702) and [v3 record 13799131](https://zenodo.org/records/13799131) are marked Restricted. Version 3 makes the metadata public but requires a form and creator approval for file access. This fails the public-access-only criterion despite the abstract’s description of EAV as public. No access request was submitted.

Synchronized EEG, audio and video capture speaking and listening in 8,400 conversational exchanges across five emotions. Sample reported in the paper — 42. Min-Ho Lee et al. (2024). [EAV: EEG-Audio-Video Dataset for Emotion Recognition in Conversational Contexts](https://consensus.app/papers/lee-shomanov-eav-eegaudiovideo-dataset-for-emotion-recognition/w:7f113d47-536e-463d-ad05-0f78a439245f/).

### 5. Voice interface interaction

Added as [voice-user-interaction](../data/datasets/voice-user-interaction.json). The reviewer checked the [Choi et al. paper](https://www.nature.com/articles/s41597-024-03887-9). Data Records describes free downloads from the [Figshare collection](https://doi.org/10.6084/m9.figshare.c.7207839). Figure 5 documents EEG, other biosignals, raw facial videos and preprocessed facial images.

| Deposit | Listed size | Reviewer observations |
| --- | ---: | --- |
| [Raw Dataset](https://doi.org/10.6084/m9.figshare.25750809) | 60.79 GB | CC0 and Download visible without signing in |
| [Preprocessed Dataset](https://doi.org/10.6084/m9.figshare.25751097) | 103.57 GB | CC0 and Download visible without signing in. Version 2 reports adding three previously missing subjects. |

The two deposits represent the same study. The version update restores records within the reported sample of 38. No files were downloaded or tested, so file contents and completeness remain unchecked. The cloud proxy returned HTTP 403 for Nature, the DOI links and the Figshare collection API. Access classification relies on the reviewer’s primary-source observations.

No match among the preceding 99 entries for the normalized paper title, first-author surname, article DOI, collection ID or either deposit ID. Two studies also report 38 participants. [CIRE](../data/datasets/cire-speech-intention.json) uses Mandarin speech perception and [Online Distraction](../data/datasets/online-distraction-attention.json) uses an fMRI attention task. Neither describes this voice-interface experiment.

Participants interacted with a voice interface. Recordings include EEG, cardiac signals, skin conductance and facial images. Sample reported in the paper — 38. Ga-Young Choi et al. (2024). [EEG Dataset for the Recognition of Different Emotions Induced in Voice-User Interaction](https://consensus.app/papers/choi-shin-eeg-dataset-for-the-recognition-of-different/w:2625fe06-1155-4443-aee3-c6e0f8fcefd1/).

### 6. FACED · Emotional responses to film

Held. **Current file access is unverified.** The reviewer confirmed that the [Scientific Data article](https://doi.org/10.1038/s41597-023-02650-w) identifies 123 participants and [Synapse project syn50614194](https://www.synapse.org/Synapse:syn50614194). The project and file list were visible without signing in. On [Data.zip (syn50614821)](https://www.synapse.org/Synapse:syn50614821), Download Options was disabled and Synapse requested sign-in to view access and permissions.

The reviewer also reported a 2024 Synapse help thread in which a user encountered a permission denial for that file and a moderator directed them to the project forum. This historical report does not establish current restrictions. No sign-in, access request or download test occurred. Keep FACED outside the catalog pending current evidence of public access to the file itself.

Participants watched 28 clips selected to evoke nine emotional states while researchers recorded 32-channel EEG. Sample reported in the paper — 123. Jingjing Chen et al. (2023). [A Large Finer-grained Affective Computing EEG Dataset](https://consensus.app/papers/chen-wang-a-large-finergrained-affective-computing-eeg/w:29f98ff7-e204-415b-8161-ff352b084f6f/).

### 7. Facial emotion perception and judgment

Added once as [facial-emotion-judgment](../data/datasets/facial-emotion-judgment.json). The [Scientific Data paper](https://www.nature.com/articles/s41597-023-02693-z) links the [OSF deposit](https://doi.org/10.17605/OSF.IO/26RHZ). The reviewer saw a [Public Project](https://osf.io/26rhz/) with CC0 1.0 Universal metadata, a Download as Zip control and folders for stimuli, behavior, EEG, fMRI, single-neuron recordings, eye tracking and code. Without signing in, the reviewer could inspect named EEG ZIP files, sizes and download counts. No file download was tested. The cloud proxy returned HTTP 403 for Nature, OSF, its API and the DOI resolver.

| Recording or task | Participants reported in the paper |
| --- | --- |
| EEG | 97 unique neurotypical participants across eight experiments |
| fMRI | 19 neurotypical participants |
| Single-neuron recordings | 16 neurosurgical patients across 22 sessions |
| Eye tracking | 24 neurotypical participants |
| Behavior and eye tracking | 18 autistic participants and 15 matched controls |
| Behavior | 3 patients with focal bilateral amygdala lesions |

The cohorts used the same facial emotion judgment task. Their overlap is unconfirmed. The catalog uses `sampleSize: 0` to display “Varies” and omit an unsupported total from participant sums. The directory and overview now group all such records separately from samples under 50.

No match among the preceding 100 records for the OSF identifier, article DOI, normalized title or full author names. Initials Yu R and Wang S occur in Caltech Conte, SMN4Lang or EmoEEG-MC. Their study designs differ. Dense Amygdala used movie fMRI in three people, distinct from the three patients with amygdala lesions reported here. Individual overlap cannot be inferred from these aggregate records.

Sai Sun et al. (2023). [A uniform human multimodal dataset for emotion perception and judgment](https://consensus.app/papers/sun-cao-a-uniform-human-multimodal-dataset-for-emotion/w:5b900e7c-aee9-4631-b16d-193633e4eb46/).

### 8. Parent–child hyperscanning

Held. The abstract identifies 62 pairs. Verify the deposit, child-data permissions and unique participant count.

Researchers recorded prefrontal activity in 33 mother–child and 29 father–child pairs during video viewing and free play. Sample reported in the paper — 62 pairs. Andrea Bizzego et al. (2022). [Dataset of parent-child hyperscanning functional near-infrared spectroscopy recordings](https://consensus.app/papers/bizzego-gabrieli-dataset-of-parentchild-hyperscanning-functional/w:26f8c7d6-89f5-4a4d-ad54-36ebe11f9826/).

### 9. Familiar and unfamiliar faces

Held. The authors report free access via [OpenfMRI](https://openfmri.org/). The [legacy record](https://openfmri.org/dataset/ds000117/) and [OpenNeuro ds000117](https://openneuro.org/datasets/ds000117) could not be checked for current terms or completeness. No ds000117 match in the original catalog.

Volunteers viewed familiar, unfamiliar and scrambled faces across two visits. Structural and diffusion MRI complement the task recordings. Sample reported in the paper — 19. Daniel G. Wakeman et al. (2015). [A multi-subject, multi-modal human neuroimaging dataset](https://consensus.app/papers/wakeman-henson-a-multisubject-multimodal-human-neuroimaging/w:9de5bee5-62b4-4bd3-8a51-d46cc99df3a3/).

## Duplicate checks and holds

Compared publication titles, author names, abbreviations and study designs with the 96 local entries. Repository-level deduplication remains incomplete. No exact normalized paper-title matches were found among the original 96 entries.

- Already listed — [social touch](https://consensus.app/papers/chen-niu-an-fnirs-hyperscanning-dataset-on-the-modulation/w:f3ce69f0-b8fb-428f-b7e6-1afde68ab751/) as `fnirs-social-touch`, [K-EmoCon](https://consensus.app/papers/park-cha-kemocon-a-multimodal-sensor-dataset-for-continuous/w:56cd0aa9-57f0-4869-b895-99130143abb0/) as `k-emocon`, [movie intracranial recordings](https://consensus.app/papers/keleş-dubois-multimodal-singleneuron-intracranial-eeg-and-fmri/w:e664cb15-437d-4252-a4ff-0e605816b32d/) as `multimodal-movie-watching-keles` and [NNDb-3T+](https://consensus.app/papers/levchenko-chowwingbom-a-neuroimaging-dataset-combining-moviewatching/w:1b475823-a534-4347-9361-d269fb21697c/) as `nndb-3t-plus`.
- [Natural Facial Expressions Dataset](https://consensus.app/papers/chen-zhang-an-fmri-dataset-in-response-to-largescale-short/w:eaf3d3b7-02d5-4f85-9aaf-be7651a58cd0/) shares the acronym NFED with [an existing natural-scenes record](../data/datasets/nfed.json). Resolve the accession and citation before adding or correcting either.
- [CABB](https://consensus.app/papers/eijk-rasenberg-the-cabb-dataset-a-multimodal-corpus-of/w:574eff13-6bf9-4d9f-9077-ea9a251744b0/) in NeuroImage lacked an abstract in the retrieved record. Check the article and corpus before classifying modalities.
- Earlier local leads about social and spatial cognition and abstract concepts point to [OSF 5yjgh](https://osf.io/5yjgh/) and [OSF cavsy](https://osf.io/cavsy/). Confirm that the projects contain reusable data.

## Access needed

The cloud proxy returned HTTP 403 for `www.ebi.ac.uk` (the repository's Europe PMC search), `doi.org`, `www.nature.com`, `pmc.ncbi.nlm.nih.gov`, `api.datacite.org`, `openfmri.org`, `openneuro.org`, `osf.io`, `api.osf.io`, `figshare.com`, `api.figshare.com`, `zenodo.org` and `datadryad.org`. Check the exact deposit hosts cited by each paper once its availability statement is accessible.
