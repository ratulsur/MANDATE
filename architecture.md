# Mandate: final architecture

Two diagrams: **(1) agent flow** (what happens to a request) and **(2) deployment** (where it runs).
Paste either block into any Mermaid renderer (GitHub, VS Code, mermaid.live).

Legend: 🟣 your sketch's agents on **OpenAI** (internal work) · 🟠 **Claude only** (public campaign
content) · ⚪ no LLM · 🟢 human step

## 1. Agent flow

```mermaid
flowchart TD
    %% ---------- Entry: four tabs ----------
    subgraph UI["Mandate web app"]
        T1["Deep search tab<br/>India / state / place / PIN"]
        T2["Response tab<br/>text · link · image"]
        T3["Engagement tab<br/>topic or user idea"]
        T4["Strategy tab<br/>place or PIN"]
    end

    %% ---------- Config read by agents ----------
    subgraph CFG["Configuration (read-only for agents)"]
        ACC[("Account file<br/>authorisation · disclosure · positions")]
        CAL[("Election calendar")]
        CTX[("Political context")]
        PER[("Personas + 6 playbooks")]
        RT[("LLM routing + cost caps")]
    end

    %% ---------- Entry agents ----------
    T1 --> GEO["geo-resolver"]
    T4 --> GEO
    GEO --> SCOUT["topic-scout<br/>ranked topic shortlist"]
    SCOUT --> PICK{{"Human picks topic"}}
    PICK --> IG["input-guard<br/>OWASP · injection isolation"]
    T2 --> IG
    T3 --> IG

    IG --> PA["post-analyst<br/>authentic? author? reply or ignore"]
    IG --> RES["researcher"]
    PA --> RES
    RES <-.-> SG["source-gatekeeper<br/>tiers · robots · access mode"]
    RES --> FC["fact-checker<br/>VERIFIED claims only"]

    %% ---------- Analysis ----------
    FC --> AN["political-analyst<br/>Prabodh-da + playbooks"]
    AN -->|strategy mode| ST["strategy-tailoring<br/>booth-level plan, talking points"]
    AN --> CS["campaign-strategist<br/>Neil Patel lens: hooks, hashtags, timing"]

    %% ---------- Creation ----------
    CS --> FMT{{"Human chooses format<br/>text · image · text+graphic · cartoon · poll"}}
    FMT --> SW["satirist-writer<br/>Kanta-da · English master"]
    FMT --> PD["poll-designer"]
    FMT --> AE["audience-engagement"]
    FMT -->|graphic| ID["infographic-designer<br/>charts · Bengali / Hindi overlay · AI label"]
    SW -.visual brief.-> CA["creative-artist<br/>non-photoreal · approved provider only"]
    CA --> ID

    %% ---------- English first: finalise the master ----------
    SW --> CG1["claim-grader · pass 1<br/>English master · atomic claims + local NLI"]
    PD --> CG1
    AE --> CG1
    ST --> CG1
    CG1 -->|REVISE| SW
    CG1 -->|BLOCK| DROP["Dropped + reason logged"]
    CG1 -->|"PASS = English master final"| LANG{"publish_language<br/>(account file)"}

    %% ---------- Translation: one translator per language ----------
    LANG -->|bn| TRBN["bengali-translator<br/>06-bengali.md · back-translation"]
    LANG -->|hi| TRHI["hindi-translator<br/>06-hindi.md · back-translation"]

    %% ---------- Post grader ----------
    TRBN --> CG2["claim-grader · pass 2<br/>translation drift vs English master"]
    TRHI --> CG2
    CG2 -->|REVISE translation| LANG
    CG2 -.publish text.-> ID
    ID --> VG["visual-grader<br/>photoreal · faces · OCR · label"]
    CG2 --> CR["compliance-reviewer<br/>MCC · defamation · calendar · labels · platform rules"]
    VG --> CR

    CR -->|"REVISE content (≤2 loops, re-graded + re-translated)"| SW
    CR -->|REVISE translation only| LANG
    CR -->|BLOCK| DROP
    CR -->|PASS| HA{{"Human approval<br/>approve · edit · reject"}}

    %% ---------- Output & learning ----------
    HA --> OUT["Final output<br/>review sheet · export · audit log"]
    OUT --> POST{{"Staff post manually<br/>FB · X · Instagram"}}
    HA --> MK["memory-keeper"]
    POST --> AR["analytics-reporter<br/>dashboard · cost per run"]

    %% ---------- Config links ----------
    ACC -.-> AN
    CTX -.-> AN
    PER -.-> AN
    CAL -.-> CR
    ACC -.-> CR
    ACC -.publish_language.-> LANG
    RT -.-> CR

    %% ---------- Styles ----------
    classDef openai fill:#EEEDFE,stroke:#534AB7,color:#26215C
    classDef claude fill:#FAEEDA,stroke:#854F0B,color:#412402
    classDef nollm fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A
    classDef human fill:#EAF3DE,stroke:#3B6D11,color:#173404
    classDef cfg fill:#FFFFFF,stroke:#888780,color:#2C2C2A

    class GEO,SCOUT,IG,PA,RES,SG,FC,AN,ST,CG1,CG2,VG,CR,MK,AR openai
    class CS,SW,PD,AE,TRBN,TRHI,CA claude
    class ID,OUT,DROP,LANG nollm
    class PICK,FMT,HA,POST human
    class ACC,CAL,CTX,PER,RT cfg
```

## 2. Deployment (free hosting; the client pays only for API usage)

```mermaid
flowchart LR
    USER["Client staff<br/>browser / phone"] --> CADDY

    subgraph OCI["Oracle Cloud Always Free · ARM VM (2 OCPU · 12 GB)<br/>Hyderabad / Mumbai · Singapore fallback"]
        CADDY["Caddy<br/>HTTPS · DuckDNS subdomain"] --> FE["Next.js frontend<br/>tabs · review queue · dashboard"]
        FE --> API["FastAPI<br/>auth · roles · runs · approvals"]
        API --> REDIS[("Redis queue")]
        REDIS --> WK["Workers<br/>LangGraph agents"]
        WK --> GW["LLM gateway<br/>routing · policy guard · cost caps"]
        WK --> NLI["Local NLI model<br/>(CPU)"]
        API --> PG[("Postgres + pgvector<br/>runs · claims · audit log (append-only)")]
        WK --> PG
        LF["Langfuse<br/>traces · cost"]
        WK -.-> LF
    end

    GW -->|"internal agents"| OAI["OpenAI API<br/>client's account · hard spend limit"]
    GW -->|"public-content agents only"| ANT["Anthropic Claude API<br/>client's account · spend limit"]
    WK --> SRC["Sources<br/>GDELT · NewsData.io · search API · RSS · govt sites"]
    WK --> OBJ[("Oracle Object Storage 20 GB<br/>snapshots · images · nightly backups")]
    API -.read-only.-> META["Meta Graph API<br/>insights only"]

    GH["Private GitHub repos"] -->|"GitHub Actions CI<br/>tests · routing guard · evals"| OCI
    GHP["GitHub Pages<br/>public Mandate website"]

    NOPOST["❌ No social-media posting credentials anywhere"]

    classDef ext fill:#E6F1FB,stroke:#185FA5,color:#042C53
    classDef warn fill:#FCEBEB,stroke:#A32D2D,color:#501313
    class OAI,ANT,SRC,META,GH,GHP ext
    class NOPOST warn
```

## Notes
- **English first:** every draft is graded in English (claim-grader pass 1) and becomes the final
  English master before any translation. A plain routing step then sends it to the translator for
  the account's `publish_language` (`bn` → bengali-translator, `hi` → hindi-translator). Claim-grader
  pass 2 checks the translation against the English master. Translation-only fixes go back to the
  translator; content fixes go back to the writer, and the English is graded again before it is
  re-translated.
- Inside Claude Code (the prototype) every agent runs on Claude. The routing in diagram 2 applies to
  the deployed app's gateway.
- The gateway refuses any OpenAI call from a Claude-only (🟠) agent and logs it as a security event.
- Production later moves to a paid India region. The diagrams stay the same except for the hosting box.
