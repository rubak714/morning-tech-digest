# 🛠️ Troubleshooting

No message this morning? Start at the top.

```mermaid
flowchart TD
  A[No message this morning] --> B{Is there a run in the Actions tab?}
  B -- no --> B1[Is the workflow switched off? Enable it, or start it by hand]
  B -- yes --> C{Which colour?}
  C -- green with a warning --> C1[The two secrets are missing]
  C -- green --> D{What does the step Send say?}
  C -- red --> E{Which step is red?}
  D -- already sent --> D1[Look further up in the chat]
  D -- Sent --> D2[Right chat ID? Is the bot muted?]
  E -- Send --> E1[Read the line that starts with Error, see below]
  E -- Remember --> E2[GitHub did not answer, run it again]
  classDef ask fill:#DBEAFE,stroke:#1D4ED8,color:#111827
  classDef fix fill:#DCFCE7,stroke:#15803D,color:#111827
  class A,B,C,D,E ask
  class B1,C1,D1,D2,E1,E2 fix
```
