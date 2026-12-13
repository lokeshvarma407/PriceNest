# Architecture

(Diagrams are Mermaid. They render on GitHub, or with a Mermaid preview extension.)

```mermaid
flowchart LR
  B[Browser: HTML, Bootstrap, JS, Chart.js] -->|pages and fetch| R[Flask routes]
  R --> C[database/catalog.py]
  R --> A[algorithms/]
  C --> A
  C --> D[(SQLite)]
  R --> D
```

## Database ER diagram

```mermaid
erDiagram
  categories ||--o{ products : groups
  products ||--o{ product_prices : "priced as"
  sellers ||--o{ product_prices : offers
  products ||--o{ price_history : tracks
  sellers ||--o{ price_history : records
  product_prices ||--o{ offers : has
  users { int id PK
          text email
          text password_hash
          text role }
  products { int id PK
             int category_id FK
             text product_name
             text brand }
  product_prices { int id PK
                   int product_id FK
                   int seller_id FK
                   int price
                   int original_price }
  price_history { int id PK
                  int product_id FK
                  int seller_id FK
                  int price
                  text recorded_at }
```

`benchmark_results` is standalone and stores each measured run.
`product_prices.delivery_info` was added to the specification for delivery details.
