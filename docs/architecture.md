# Pathfinder AI — Architecture

> Diagram source. Export this Mermaid diagram to `docs/architecture.png`
> (e.g. via the Mermaid Live Editor at https://mermaid.live or the
> `mermaid-cli`) to produce the image referenced in the README.

## Agent pipeline

```mermaid
flowchart TD
    U([User message]) --> ORCH[orchestrator\nSequentialAgent]

    subgraph Pipeline
      direction TB
      D[discovery_agent] --> S[skills_agent]
      S --> R[roadmap_agent]
      R --> FAN{{advisory_fanout\nParallelAgent}}
      FAN --> SCH[scholarship_agent]
      FAN --> POR[portfolio_agent]
      FAN --> INT[interview_agent]
      SCH --> SYN[synthesizer]
      POR --> SYN
      INT --> SYN
    end

    ORCH --> D
    SYN --> PLAN([Career plan - Markdown])

    %% Tools / skills
    S -. uses .-> CSK[career_skill]
    S -. uses .-> GSK[github_skill]
    POR -. uses .-> GSK
    INT -. uses .-> ISK[interview_skill]

    %% Optional MCP servers (distributed tool sources)
    GSK -. optional MCP .-> MGH[(github_server)]
    R  -. optional MCP .-> MYT[(youtube_server)]
    SCH -. optional MCP .-> MSE[(search_server)]

    %% Cross-cutting security
    PII[[pii_filter]] -. scrubs logs .- ORCH
    CON[[consent_manager]] -. gates GitHub .- GSK
```

## How state flows

Each agent writes its structured output into the shared ADK session state via an
`after_agent_callback`; downstream agents read it through `{key}` templating in
their instructions.

| Agent              | Writes state key   | Reads from state                          |
|--------------------|--------------------|-------------------------------------------|
| `discovery_agent`  | `user_profile`     | — (the raw user message)                  |
| `skills_agent`     | `skill_assessment` | `user_profile`                            |
| `roadmap_agent`    | `roadmap`          | `user_profile`, `skill_assessment`        |
| `scholarship_agent`| `scholarships`     | `user_profile`, `roadmap`                 |
| `portfolio_agent`  | `portfolio_plan`   | `user_profile`, `skill_assessment`        |
| `interview_agent`  | `interview_prep`   | `user_profile`, `skill_assessment`        |
| `synthesizer`      | `final_plan`       | all of the above                          |

## Notes

The per-agent services are collapsed into a single process (matching the flat
layout). The `mcp/` servers provide an optional distributed surface that any MCP
client can consume out-of-process.
