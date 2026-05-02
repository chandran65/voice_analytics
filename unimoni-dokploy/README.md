# Unimoni UI & Backend

## Pre-requisites
- Docker & docker compose plugin installed
- uv[https://docs.astral.sh/uv/]

## Data Model

Copy and past the below here: https://dbdiagram.io/

```
Table Agent {
  id integer [primary key]
  branch id [ref: > Branch.id]
  agent_name string
}

Table Country {
  id integer [primary key]
  name string
  code string
}

Table Zone {
  id integer [primary key]
  name string
  code string
  country_id int [ref: > Country.id]
}

Table Region {
  id integer [primary key]
  name string
  code string
  zone_id int [ref: > Zone.id]
}

Table Branch {
  id integer [primary key]
  name string
  code string
  region_id int [ref: > Region.id]
}

Table Conversation {
  id integer [primary key]
  agent_id integer [ref: > Agent.id]
  transcript text
  call_summary text
  transcript_language string
  emotion_of_agent string
  emotion_of_client string
  requirement text
}

Table ConversationQuality {
  id integer [primary key]
  conversation_id integer [ref: - Conversation.id]
  opening_and_introduction_score float
  opening_and_introduction_reason text
  opening_and_introduction_max_score float

  active_listening_and_understanding_score float
  active_listening_and_understanding_reason text
  active_listening_and_understanding_max_score float

  product_or_process_knowledge_score float
  product_or_process_knowledge_reason text
  product_or_process_knowledge_max_score float

  tone_and_attitude_score float
  tone_and_attitude_reason text
  tone_and_attitude_max_score float

  problem_resolution_score float
  problem_resolution_reason text
  problem_resolution_max_score float

  object_handling_score float
  object_handling_reason text
  object_handling_max_score float

  professionalism_and_etiquette_score float
  professionalism_and_etiquette_reason text
  professionalism_and_etiquette_max_score float

  cross_selling_score flaot
  cross_selling_reason text
  cross_selling_max_score float

  wrap_up_and_next_steps_score float
  wrap_up_and_next_steps_reason text
  wrap_up_and_next_steps_max_score float

  overall_feedback_reason text
}
```
![Data Model](db.png)

## Local Setup
- Clone the repo, checkout `dokploy` branch
```
git@github.com:akaiketech/unimoni.git
git checkout dokploy
```
- Install the dependencies using UV
```
uv sync --group backend --group migrations --group ui
```
- Setup the credentials inside `creds` folder

- Setup the `.env` file:
```
DATA_ROOT=
POSTGRES_USER=
POSTGRES_PASSWORD=
DB_HOST=
POSTGRES_DB=
ELEVENLABS_API_KEY=
SARVAM_API_KEY=
OPENAI_API_KEY=
GOOGLE_APPLICATION_CREDENTIALS="creds/default-254507-d6a570e2d0ff.json"
```

- Run the migrations in the database
Launch a postgres instance using docker and run the migrations:
```
docker run \
  -e POSTGRES_USER=user \
  -e POSTGRES_PASSWORD=d21R7htAD1vK \
  -e POSTGRES_DB=unimoni_db \
  -p 5432:5432 \
  -v $(pwd)/data:/var/lib/postgresql/ \
  postgres
  
alembic upgrade head
```
- Launch the UI and backend in separate terminals
```
uvicorn api.app:app --host localhost --port 8000
streamlit run ui/Dashboard.py --server.address localhost --server.port 8501
```

## Docker Compose Setup
- Setup the credentials in `creds` folder
- Clone the repo and run `docker compose up`. It will be automatically build, run the migrations and run the app

# Very Important
Understand the code and data model very thoroughly before making any changes.
