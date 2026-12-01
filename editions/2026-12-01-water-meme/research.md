# AI in Philippine data centers: what is actually running

Research for the "Inuubos niyo tubig namin" meme, 2026-12-01. Every claim below has a source at the bottom. Where something is announced but not built, it says so.

## The short answer

**The premise "AI is not being run by any Philippine data center" is false.** AI already runs on Philippine soil, in at least four concrete ways:

1. **ePLDT's Pilipinas AI**, a sovereign AI platform hosted at VITRO Sta. Rosa, built with Dell Technologies and Katonic AI, expanded with Vantiq in June 2026. It exists so enterprises and government can build and run models with data staying inside the Philippines.
2. **ePLDT GPU-as-a-Service**, the first in the country, using NVIDIA-powered servers at VITRO Sta. Rosa, a 50 MW AI-ready facility that supports up to 50 kW per rack and is built for NVIDIA H100 and H200.
3. **DOST-ASTI's COARE**, the national supercomputing facility, whose GPU utilization rose 54% since 2020 and more than doubled in the past year. DOST is building a national AI research hub on top of it.
4. **PLTAT's Filipino language models**, Llama 3.1 8B fine-tunes for Filipino, Hiligaynon and Kapampangan, published on Hugging Face.

What is true is narrower and still useful for the meme: **the frontier AI that Filipinos use every day is not hosted here.** ChatGPT, Gemini and Claude are served from data centers abroad. The Philippines has AI infrastructure, but it is enterprise, sovereign and small compared with the hyperscale capacity people imagine when they say "AI data center."

## What is operational now

| Facility | Operator | Location | Capacity | AI status |
|---|---|---|---|---|
| VITRO Sta. Rosa (VSR) | ePLDT / VITRO | Laguna | 50 MW | AI-ready, NVIDIA H100/H200, GPUaaS, Pilipinas AI |
| VITRO Makati 1 and 2, Pasig, Paranaque, Cebu 2 | ePLDT / VITRO | Metro Manila, Cebu | not stated | Enterprise colocation; mixed closed-loop and hybrid cooling |
| Digital Edge NARRA1 | Digital Edge | Laguna | 10 MW | Operating since 2023 |
| A-FLOW ML1 | AyalaLand Logistics / FLOW | Laguna | 6 MW first phase, 36 MW eventual | Opened November 2025 |
| Digital Halo campus | Digital Halo | Cainta, Rizal | not stated | Hyperscale campus |
| Alibaba Cloud Manila region | Alibaba Cloud | Manila | region `ap-southeast-5` | General cloud region since 2021 |
| DOST-ASTI COARE | DOST-ASTI | Quezon City | national supercomputer | HPC and AI research, GPU utilization up 54% since 2020 |

Market totals from BMI in September 2026: **44 facilities, about 140 MW live, 43 MW under construction, 221 MW planned.** Manila and the Laguna/Cavite corridor hold most of it.

## What is announced but not operating

| Project | Backer | Location | Scale | Status |
|---|---|---|---|---|
| YCO Cloud + Aolani AI cluster | YCO Cloud (PH), Aolani (SG) | Science Park of the Philippines site | more than 10,000 NVIDIA Blackwell Ultra GPUs, GB300 NVL72 | First phase targeted Q1 2027 |
| STT GDC Fairview | STT GDC | Quezon City | 124 MW at full build | Planned; NVIDIA DGX-ready, liquid-cooling showroom |
| ePLDT Cavite | ePLDT | Cavite | at least 100 MW | Prospective |
| Pax Silica hub | US-led coalition, Philippines joined April 2026 | New Clark City, Capas, Tarlac | 1,600 ha site; up to 90 million liters of water a day; 3 GW power | Framework stage; infrastructure from H2 2027, commercial operations 2028 at the earliest |
| WS Hyperscale AI Campus | Norwegian proponent | Oton, Iloilo | 50 MW, USD 330 million, 500 cubic meters of water a day | **Withdrawn** 16 August 2026 after the water consultation |

## Hyperscaler regions: who is actually here

This is where a lot of online claims go wrong, including one I had to correct.

| Provider | Philippine region? | Evidence |
|---|---|---|
| **Alibaba Cloud** | **Yes** | Manila region, ID `ap-southeast-5`, listed in Alibaba Cloud's own region docs |
| **AWS** | No, only a Local Zone | Manila Local Zone exists; a full AWS Region is proposed, part of a possible USD 5 billion investment discussed with Malacañang in July 2026 |
| **Google Cloud** | No | Manila is a point of presence, not a region; Google's region list does not include Manila |
| **Oracle Cloud** | No | Oracle's official public region list has no Manila; earlier third-party claims of an Oracle Manila region are wrong |
| **Microsoft Azure** | Not confirmed | "Microsoft Cloud for Philippines" was announced as a multi-year buildout with capacity targeted from 2026, but no official Philippine region is confirmed |

So the only true hyperscale cloud region in the Philippines is Alibaba's. That matters for the meme: the AI apps people use mostly run outside the country.

## Which AI models run here

- **No frontier model is publicly hosted in a Philippine data center.** There is no Philippine region for OpenAI, Google DeepMind, Anthropic, Meta or DeepSeek. A prompt to ChatGPT is not served from Sta. Rosa.
- **What is hosted is enterprise and sovereign AI.** Pilipinas AI lets organizations deploy models and applications locally. ePLDT does not publish which models its customers run.
- **Local open models exist.** PLTAT publishes Llama 3.1 8B fine-tunes for Filipino, Hiligaynon and Kapampangan. SEA-LION, the regional SEA model family, is a Singapore initiative, not a Philippine-hosted one.
- **No public benchmark ranking** places a frontier model in a Philippine facility. MLPerf and similar leaderboards do not list Philippine data centers.

## Who uses these data centers

- **ePLDT** names the sectors, not the companies: banking, fintech, healthcare, logistics and government for GPUaaS and Pilipinas AI.
- **DOST-ASTI** runs government research workloads on COARE, including FASSSTER for pandemic surveillance, climate modeling and rice genome work.
- **YCO Cloud** is the local infrastructure partner for the 10,000-GPU cluster; **Aolani** finances, deploys and operates it; **Science Park of the Philippines** provides the site's power, water and connectivity.
- **No public list of startup tenants exists.** Any claim that a specific startup runs on a specific PH data center needs a company disclosure, not an assumption.

## The water question, honestly

The "inuubos niyo tubig namin" comment is not baseless everywhere. It is aimed at the wrong target in most comment sections.

- **Pax Silica is the real water story.** The US-backed AI and semiconductor hub at New Clark City is projected to need **65 to 90 million liters of water a day**, more than three times the current water system serving New Clark City, which has a capacity of about 20 million liters a day against demand under 3 million. The BCDA plans to draw from the Bangut, O'Donnell and Abacan rivers, with desalination from Subic as a third option. Senate hearings in August 2026 exposed missing consultations and conflicting household counts. This is a legitimate fight.
- **The Iloilo project died on the water question.** The 50 MW Oton proposal needed about 500 cubic meters a day and used hybrid cooling with direct-to-chip liquid cooling and adiabatic towers. The proponent walked out of the consultation and withdrew the proposal on 16 August 2026.
- **Existing PH data centers are not all water-guzzlers.** S&P Global Ratings notes that several VITRO sites (Makati 1, Cebu 2, Pasig, Paranaque) use closed-loop cooling, while Makati 2 and Santa Rosa use hybrid systems with higher water usage effectiveness. VITRO targets a 2% year-on-year reduction in average PUE and has a 1 MWp solar installation at Santa Rosa.
- **The meme's target is the reflex, not the legit fight.** The person commenting under an AI-generated image is usually not talking about Pax Silica. They are talking about the ChatGPT tab they have open, which is hosted abroad.

## What this means for the post

Do not say "walang AI sa Pilipinas." It is false and easy to disprove: Pilipinas AI, GPUaaS and COARE exist.

The defensible line is:

> The AI you are angry at is not here. The AI that is here is enterprise and sovereign, and the water-heavy project is Pax Silica, which locals are already questioning.

That is the meme: the commenter yells "inuubos niyo tubig namin" at the AI they use every day, and the AI answers that it is hosted in another country.

## Sources

- BMI via TechNode Global, *Philippines data center pipeline expands as AI demand drives larger campuses*, 2026-09-28: <https://technode.global/2026/09/28/philippines-data-center-pipeline-expands-as-ai-demand-drives-larger-campuses-bmi/>
- TechNode Global, *Aolani and YCO Cloud on building an AI compute hub in the Philippines*, 2026-10-21: <https://technode.global/2026/10/21/aolani-yco-cloud-philippines-blackwell-compute-qa/>
- ePLDT, *ePLDT teams up with Dell Technologies and Katonic AI to power Pilipinas AI*: <https://www.epldt.com/epldt-teams-up-with-dell-technologies-and-katonic-ai-to-power-pilipinas-ai/>
- BusinessWorld, *ePLDT partners with Vantiq to expand sovereign AI platform*, 2026-06-26: <https://bworldonline.com/corporate/2026/06/26/759318/epldt-partners-with-vantiq-to-expand-sovereign-ai-platform/>
- Newsbytes.PH, *ePLDT preparing for AI surge with pioneering GPU-as-a-Service*, 2024-12-31: <https://newsbytes.ph/2024/12/31/epldt-preparing-for-ai-surge-with-pioneering-gpu-as-a-service/>
- Newsbytes.PH, *DOST to launch national AI research hub*, 2026-02-20: <https://newsbytes.ph/2026/02/20/dost-to-launch-national-ai-research-hub/>
- PLTAT Filipino Llama 3.1 models on Hugging Face: <https://huggingface.co/models?other=philippine-languages>
- Alibaba Cloud supported regions, Philippines (Manila), `ap-southeast-5`: <https://help.aliyun.com/en/sls/sls-supported-regions1>
- Oracle public cloud regions (no Manila): <https://www.oracle.com/cloud/public-cloud-regions/>
- Google Cloud locations (Manila PoP, no region): <https://cloud.google.com/about/locations>
- PNA, *Marcos, AWS execs tackle possible $5-B investment*, 2026-07-08: <https://www.pna.gov.ph/articles/1278994>
- SDxCentral, *AWS launches Local Zone in Manila*: <https://www.sdxcentral.com/news/aws-launches-local-zone-in-manila-philippines/>
- Philstar, *AI manufacturing hub at Clark would need up to 90 million liters of water daily*, 2026-08-14: <https://www.philstar.com/headlines/2026/08/14/2549255/ai-manufacturing-hub-clark-would-need-90-million-liters-water-daily>
- Al Mayadeen English, *Philippines faces protests over US-backed AI hub*: <https://alpha-en.almayadeen.net/news/politics/philippines-faces-protests-over-us-backed-ai-hub>
- Inquirer, *A pitch for AI meets reality check in Iloilo town*: <https://newsinfo.inquirer.net/2285166/a-pitch-for-ai-meets-reality-check-in-iloilo-town/amp>
- GMA News, *Proposal to build AI data center in Iloilo town withdrawn*, 2026-08-17: <https://www.gmanetwork.com/regionaltv/news/115201/proposal-to-build-ai-data-center-in-iloilo-town-withdrawn/story/>
- S&P Global Ratings, VITRO data center water and cooling commentary (paywalled): <http://www.spglobal.com/ratings/en/regulatory/delegate/getPDF?articleId=3589186&type=COMMENTS&defaultFormat=PDF>

