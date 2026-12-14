# Campus Wallet · от Endterm до защиты

**Финальный прогон выполнен 14 декабря 2026 года.** Для защиты открой [короткий сценарий команд](DEMO_RU.md). [Результаты B1–B9](evidence/final/CWFB-MADI-RUN03/), [отчёт](report/Kenzhebayev_Madi_Final_Report.docx), [презентация](report/slides/Kenzhebayev_Madi_Final_Slides.pptx) и [журнал](WORKLOG.md) входят в локальный `final-release`. Код измерений — `a5af00c`. Сравнение исходников с тегом приведено в README. Пункты со списком правок и настройкой описывают путь от Endterm. На готовом стенде правки уже внесены. Для самостоятельного повторения используй новый RUN_ID и отдельный чистый клон. Не повторяй начальную настройку поверх действующего стенда.

**Готовый стенд.** Для защиты выполни [DEMO_RU.md](DEMO_RU.md) в корне репозитория. Разделы 1–4 ниже описывают воспроизведение эксперимента с новым RUN_ID. Не запускай подготовку с тем же номером, чтобы случайно не перезаписать логи. Для расширенной демонстрации из раздела 5 используй шаг 3 в уже подготовленном клоне.

Для воспроизведения с нуля используй собственные локальные секреты и свободный RUN_ID. Для нового клона возьми `.env.example`, заполни параметры шага 2, создай бакет в B1 и подготовь тома. На совершенно новой установке старых данных Endterm не будет.

### Контрольный список для нового запуска

Отмечай пункты только после проверки своих файлов под новым `RUN_ID`. В этом списке B1–B9 обозначают шаги Part B методички.

- [ ] **B1.** Подключить старые тома, получить три узла и RF3, запустить два воркера. Сохранить `cluster.txt` и `health.json`.
- [ ] **B2.** Создать свои счета, отправить 25.00, показать оба баланса и две проводки в `wallet.jsonl` и `ledger.json`.
- [ ] **B3.** Повторить тот же ключ. Отдельно проверить два одновременных списания по 80 со счёта на 100 в `race.jsonl`.
- [ ] **B4 и Part A.** Проверить чек и его копию. На новом обычном файле показать потерю и восстановление. Сохранить `receipt.jsonl` и `ordinary.jsonl`.
- [ ] **B5.** Остановить владельца задачи, проверить смену воркера, время и число попыток по `lease-*.txt`.
- [ ] **B6.** Провести два опыта с полным восстановлением между ними. Заполнить таблицу отказов по `one-*` и `two-*`.
- [ ] **B7.** Сверить суммы и проводки после каждого сбоя, сохранить полный вывод семи тестов в `pytest.txt`.
- [ ] **B8.** Развернуть чистую версию `final-release`, пересоздать контейнеры, сравнить `before.json` и `after.json`, проверить новый платёж и restore.
- [ ] **B9.** Сделать по 50 запросов с 1, 5 и 10 клиентами. Сохранить исходные результаты, таблицу и график.
- [ ] **Сдача.** Подготовить `evidence/run_manifest.txt`, журнал вклада, отчёт на 5–7 страниц и 10–12 слайдов. Проверить локальный тег и отрепетировать 10-минутную демонстрацию и viva.

По **B8 и B9 прикреплённого DOCX** единственный новый тег — **`final-release`**. Старый `endterm-pre-defense` остаётся на месте. Тег создашь в B8 после проверок. Папка `evidence/final/` служит для файлов замеров.

| Что ищешь | Куда идти |
|---|---|
| Запуск из старого проекта | [Подготовка](#prepare) → [B1](#cluster) |
| Кошелёк, гонка, файл и чек | [B2–B4](#wallet) |
| Падение воркера и БД | [B5](#lease) → [B6](#raft) |
| Тесты, повторное развёртывание, нагрузка | [B7](#tests) → [B8](#deploy) → [B9](#load) |
| Что сдавать и показывать | [Сдача](#submission) → [Защита](#defense) |

**Скриншоты.** В D1 просят показать финальный `RUN_ID` в ответе API, чеке и результате резервного копирования. В B6 нужны виды лидерства до и после отказа. Ниже отмечены только эти кадры. Для остальных шагов сохраняются исходные логи. На снимки не должны попадать `.env`, токены, ключи или история команд с секретами.

## Результат проверки репозитория до изменений

| Нашлось | Что это закрывает |
|---|---|
| `main`, HEAD `8e43aeb`, четыре коммита от 07.12.2026, тег `endterm-pre-defense` | История Endterm сохранена. Тега `final-release` и журнала финальной работы пока нет. В §2 указано имя `campus-wallet-backup`, твой репозиторий называется `Madik981/campus-wallet-system`. Продолжай в том же репозитории. Если приводишь имя к §2, переименуй существующий репозиторий с сохранением истории, обнови `origin` и укажи фактическую ссылку в manifest. |
| `evidence/`, шесть старых PNG, отчёт и PPTX Endterm | В старом `CWFB-MADI-RUN01` есть три совпадающих SHA-256, проверка байтов, 401/422 и **один** пройденный тест. Это хорошая основа Part A. Повтори проверку файла в полном стеке. |
| `app/`, SQL, два исходных скрипта и шесть тестов | Совпадают с Part C по содержимому без пустых строк и хвостовых пробелов. Синтаксис проверен. В Compose порты уже ограничены `127.0.0.1`. Профиль `cluster` содержит все семь сервисов. |
| `../Kenzhebayev_Madi_Endterm/.env`, Docker volumes `kenzhebayev_madi_endterm_yb1-data` и `kenzhebayev_madi_endterm_minio-data` | Эти ресурсы найдены отдельно от текущего каталога. В корне проекта `.env` отсутствовал. Поэтому ниже явно выбрано **старое имя Compose-проекта**. Доступность старого файла проверим после запуска. |
| Диагностика на отдельной копии | На исходном коде упал тест повторного платежа. После правки из шага 1 в копии прошли все шесть тестов. Для отчёта нужны собственные измерения B1–B9 с SHA твоей версии. |
| В репозитории нет финальных замеров и материалов | Нужны отказ одного и двух узлов, сверка, нагрузка 1/5/10, redeploy, финальный manifest, отчёт и слайды. Статус каждого эксперимента бери из своего вывода. |

Дополнение к Part C — [scripts/final_lab.py](scripts/final_lab.py). Работает в контейнере `api`, использует существующие маршруты, boto3 и SQL. Команды `wallet`, `race` и `file` каждый раз создают новые тестовые данные. `file` удаляет только свой свежий оригинал после сверки с бэкапом. `receipt` сохраняет оригинал и создаёт restored-копию. `audit` только читает. `probe` делает настоящие переводы тестовых кредитов по 1.00.

<a id="prepare"></a>
## 1. Проверь окружение и контракт повтора

Запусти Docker Desktop в режиме Linux containers. Освободи около 8 ГБ RAM. Python 3.12 и пакеты берутся из Dockerfile. Не запускай старый стек параллельно. **Не используй `down -v`, `volume prune` и удаление томов в Docker Desktop.**

```powershell
$PSVersionTable.PSVersion
git status -sb
git log -5 --oneline
git tag
docker version
docker compose version
aws --version
docker volume ls --filter name=kenzhebayev_madi_endterm
docker ps --format '{{.Names}}  {{.Ports}}'
git check-ignore .env
```

Нужны секция Server, оба старых тома и свободные порты 5433, 15433, 8000, 9000, 9001. Если старые тома пропали, проверь Docker context и Linux engine до запуска. Не создавай пустую замену под старым именем. `git check-ignore` должен вывести `.env`.

В релизе уже исправлена выдача 201 при повторе. Функция `replay_transfer` возвращает 200 с теми же ID для идентичного тела и 409 при изменении реквизитов. Новая операция создаётся с кодом 201. См. тест `test_wallet_transfer_and_idempotency`. Не применяй исправление повторно.

## 2. Сохрани настройки и подготовь версию для развёртывания

Ниже используется новый идентификатор `CWFB-MADI-RUN04` и прежний приватный бакет. Префикс из `RUN_ID` разделяет объекты разных прогонов. Убедись, что RUN04 свободен, иначе выбери следующий номер. Не меняй его в середине измерений.

```powershell
$root = (Get-Location).Path
$old = '../Kenzhebayev_Madi_Endterm/.env'
if (Test-Path .env) { throw 'Existing .env: check it without overwriting' }
if (!(Test-Path $old)) { throw 'Locate your Endterm .env first' }
$lines = Get-Content -LiteralPath $old
$lines = $lines -replace '^RUN_ID=.*$', 'RUN_ID=CWFB-MADI-RUN04'
$lines = $lines -replace '^DATABASE_URL=.*$', 'DATABASE_URL=postgresql://yugabyte:yugabyte@yb1:5433,yb2:5433,yb3:5433/yugabyte?target_session_attrs=any'
$lines = $lines -replace '^WORKER_DELAY_SECONDS=.*$', 'WORKER_DELAY_SECONDS=0'
$lines = $lines -replace '^LEASE_SECONDS=.*$', 'LEASE_SECONDS=15'
$lines | Set-Content .env -Encoding utf8
git status --short
```

При уже готовом `.env` проверь эти четыре значения вручную. Для текущего формата нужны простые строки `KEY=value` без кавычек. Оставь прежние локальные ключи MinIO, `S3_ENDPOINT_URL_INTERNAL=http://minio:9000` и отдельный секретный `ADMIN_TOKEN`. Не выводи `docker compose config` без `--quiet`. Если начинаешь с чистого компьютера, возьми `.env.example`, задай собственные случайные секреты и уникальный бакет, затем используй те же четыре значения. Это будет новый стенд без старых данных.

Для повторного запуска используй существующий тег `final-release`. Для первого запуска автор фиксирует исходники перед B1 и ставит тег в B8. Для проверки готового релиза сначала выполни `git switch --detach final-release` в отдельном клоне или замени строку `$tested = git rev-parse HEAD` ниже на `$tested = git rev-parse 'final-release^{commit}'`.

Проверь, что коммиты создались, а `git status --short` пуст. Для испытаний сделай чистую локальную копию ровно этого коммита. Следующий блок нужен один раз. Если копия уже существует и ты продолжаешь тот же прогон, переходи к шагу 3.

```powershell
$root = (Get-Location).Path
$tested = git rev-parse HEAD
$release = Join-Path $root '.demo/release'
git clone --no-local "$root" "$release"
if ($LASTEXITCODE) { throw 'Check the checkout directory' }
git -C "$release" switch --detach $tested
if ($LASTEXITCODE) { throw 'Checkout failed' }
Copy-Item -LiteralPath "$root/.env" -Destination "$release/.env"
```

`.demo/` и `.env` уже игнорируются Git. Клон локальный, внешняя публикация к этому моменту не нужна. Если изменил код после измерений, укажи проверенный SHA и повтори затронутые проверки на новой версии. Не перезаписывай опубликованные теги.

## 3. Инициализируй терминал

**При повторном открытии PowerShell** снова открой корень исходного репозитория и выполни этот блок. В нём настраиваются команды и отдельная папка результатов. Секреты действуют в этом процессе. Закрой окно после работы, чтобы его переменные AWS не использовались для других задач.

```powershell
$root = (Get-Location).Path
$release = Join-Path $root '.demo/release'
Set-Location -LiteralPath $release
$ErrorActionPreference = 'Stop'
$env:COMPOSE_PROJECT_NAME = 'kenzhebayev_madi_endterm'
$env:COMPOSE_PROFILES = 'cluster'
$base = 'http://127.0.0.1:8000'
$cfg = @{}
foreach ($line in Get-Content .env) {
    if ($line -match '^([A-Z0-9_]+)=(.+)$') {
        $cfg[$Matches[1]] = $Matches[2]
        [Environment]::SetEnvironmentVariable($Matches[1], $Matches[2], 'Process')
    }
}
$env:AWS_SESSION_TOKEN = $null
$env:AWS_SECURITY_TOKEN = $null
$run = $cfg.RUN_ID
if ($run -notmatch '^CWFB-[A-Za-z0-9-]{3,45}$') { throw 'Check the lab RUN_ID' }
$headers = @{'X-Admin-Token'=$cfg.ADMIN_TOKEN}
$s3 = @('--endpoint-url','http://127.0.0.1:9000','--region','us-east-1','--no-cli-pager')
function Confirm-CwExit {
    if ($LASTEXITCODE -ne 0) { throw "Command failed ($LASTEXITCODE)" }
}
function Wait-CwApi {
    for ($i=0; $i -lt 60; $i++) {
        try { $h = Invoke-RestMethod "$base/health" -TimeoutSec 4 } catch { $h = $null }
        if ($h.status -eq 'ok' -and $h.run_id -ceq $run) { return $h }
        Start-Sleep 2
    }
    throw 'Check docker compose logs --tail=60 api'
}
function Invoke-CwSql([string]$query) {
    docker compose exec -T yb1 bin/ysqlsh -h yb1 -U yugabyte -d yugabyte -v ON_ERROR_STOP=1 -c $query
    Confirm-CwExit
}
function Show-CwCluster {
    Get-Date -Format o
    docker compose ps -a
    Invoke-CwSql 'SELECT host,port,node_type,cloud,region,zone FROM yb_servers() ORDER BY host;'
    $masters = 'yb1:7100,yb2:7100,yb3:7100'
    if ('yb2' -notin (docker compose ps --services --status running)) { $masters = 'yb1:7100,yb3:7100' }
    $cmd = @('compose','exec','-T','yb1','bin/yb-admin','--master_addresses',$masters,'--timeout_ms','8000')
    docker @cmd list_all_masters
    Confirm-CwExit
    docker @cmd list_all_tablet_servers
    docker @cmd get_universe_config
    foreach ($t in 'accounts','transfers','ledger_entries','files','backup_jobs') {
        "Table $t"
        docker @cmd list_tablets ysql.yugabyte $t 0 include_followers
    }
}
function Invoke-CwLab([string]$name, [string]$action) {
    docker compose exec -T api python -m scripts.final_lab $action @args |
        Tee-Object -FilePath "$ev/$name.jsonl"
    Confirm-CwExit
}
function Wait-CwQueue([string]$name) {
    for ($i=0; $i -lt 60; $i++) {
        $row = Invoke-CwLab $name audit | ConvertFrom-Json
        if ($row.unfinished -eq 0) { return $row }
        Start-Sleep 3
    }
    throw 'Queue not empty. Check backup_jobs and worker logs.'
}
$ev = Join-Path $root "evidence/final/$run"
if ($run -in "CWFB-MADI-RUN02","CWFB-MADI-RUN03") { $ev = Join-Path $root (".demo/live-" + (Get-Date -Format yyyyMMdd-HHmmss)) }
New-Item -ItemType Directory -Force "$ev/screenshots" | Out-Null
if (!(Test-Path "$ev/start.txt")) { Get-Date -Format o | Set-Content "$ev/start.txt" }
git status --short
$tested = git rev-parse HEAD
Confirm-CwExit
if ((Test-Path "$ev/commit.txt") -and (Get-Content "$ev/commit.txt") -ne $tested) {
    throw 'This RUN_ID already has results from another commit'
}
$tested | Tee-Object "$ev/commit.txt"
git tag --points-at HEAD
docker compose config --quiet
Confirm-CwExit
docker compose config --services
if (Test-Path "$ev/wallet.jsonl") {
    $w = Get-Content "$ev/wallet.jsonl" | ConvertFrom-Json
    $tid = $w.first.transfer_id
    $rid = $w.first.receipt.file_id
    $from = $w.first.from_account
    $to = $w.first.to_account
}
```

Проверь SHA и семь имён. До B8 список тегов текущего коммита может быть пустым. Дальше работай из `.demo/release`. Для RUN02 и RUN03 `$ev` ведёт в новую папку внутри `.demo`, а для нового номера — в `evidence/final/` основного проекта. Повтор команды с тем же именем файла может перезаписать его. Для повторного эксперимента сохрани первый лог и поменяй имя нового.

В течение работы обновляй `WORKLOG.md` **в исходном каталоге**. По завершении содержательного этапа, например после B4 или после B6, проверь записи и зафиксируй их через `git -C "$root" add -- WORKLOG.md`, затем `git -C "$root" commit -m "Record wallet and receipt checks"`. Подставь сообщение о фактически выполненной работе. Новые записи в журнале не меняют SHA кода в тестовой копии.

<a id="cluster"></a>
## B1. Подключи прежний MinIO и расширь БД до трёх узлов

### 1. Проверь MinIO

```powershell
docker compose up -d minio
Confirm-CwExit
curl.exe -fsS --retry 12 --retry-delay 2 --retry-connrefused http://127.0.0.1:9000/minio/health/live
Confirm-CwExit
aws s3api head-bucket --bucket $cfg.S3_BUCKET @s3
Confirm-CwExit
aws s3 ls "s3://$($cfg.S3_BUCKET)/backups/CWFB-MADI-RUN01/" @s3
```

Успешный `head-bucket` может ничего не вывести. Ожидается старый префикс `79421613-858e-4abb-92a6-8554587bba69/`. При 403 проверь ключи и имя проекта. При 404 сверь том и бакет со старым manifest. Только для заведомо нового пустого стенда создай бакет один раз командой `aws s3api create-bucket --bucket $cfg.S3_BUCKET @s3`, затем повтори проверку.

### 2. Запускай yb1 → yb2 → yb3 по очереди

На новых томах образу может не хватать прав. Команда ниже меняет владельца только корня каталога данных остановленного сервиса. Она не чистит содержимое. Не выполняй её параллельно с другим запуском. Если три узла уже образуют кластер, подними их вместе через `docker compose up -d yb1 yb2 yb3` и переходи к проверке кластера.

```powershell
foreach ($node in 'yb1','yb2','yb3') {
    $running = docker compose ps --services --status running
    if ($node -notin $running) {
        docker compose run --rm --no-deps --user 0 --entrypoint /bin/sh $node -c 'chown yugabyte:users /home/yugabyte/yb_data'
        Confirm-CwExit
        docker compose up -d $node
        Confirm-CwExit
    }
    $ready = $false
    for ($i=0; $i -lt 60; $i++) {
        Start-Sleep 3
        docker compose exec -T $node bin/ysqlsh -h $node -U yugabyte -d yugabyte -c 'SELECT count(*) FROM yb_servers();' 2>$null
        if ($LASTEXITCODE -eq 0) { $ready = $true; break }
    }
    if (!$ready) { docker compose logs --tail=60 $node; throw "$node not ready" }
}
docker compose exec -T yb1 bin/yugabyted status --base_dir=/home/yugabyte/yb_data
Invoke-CwSql 'SELECT host,port,node_type,cloud,region,zone FROM yb_servers() ORDER BY host;'
```

### 3. Запусти приложение и проверь реплики

```powershell
docker compose up -d --build api
Confirm-CwExit
Wait-CwApi | ConvertTo-Json | Tee-Object "$ev/health.json"
Invoke-CwSql "SELECT run_id,file_id,status FROM files WHERE file_id='79421613-858e-4abb-92a6-8554587bba69';"
Invoke-CwSql "SELECT (SELECT count(*) FROM accounts WHERE run_id='$run') AS accounts, (SELECT count(*) FROM files WHERE run_id='$run') AS files;"
Invoke-CwSql "SELECT f.run_id,j.status,count(*) FROM backup_jobs j JOIN files f USING(file_id) WHERE j.status<>'VERIFIED' GROUP BY f.run_id,j.status;"
```

На сохранённом стенде проверь старый `file_id` и отсутствие незавершённых старых задач. При первом старте нового RUN_ID оба счётчика для него должны быть нулевыми. Если имя занято прошлым прогоном, выбери свободное в обоих локальных `.env`, повтори шаг 3 из корня и заново подними API. При продолжении своего запуска сохрани прежнее имя. `claim_job()` в релизе ограничивает выбор по `RUN_ID`. Если есть чужие или старые незавершённые задачи, сначала выясни их происхождение. Не удаляй строки для красивой статистики.

```powershell
docker compose --profile cluster up -d --build
Confirm-CwExit
Wait-CwApi | Format-List
Show-CwCluster | Tee-Object "$ev/cluster.txt"
docker stats --no-stream | Select-String $env:COMPOSE_PROJECT_NAME | Tee-Object "$ev/stats.txt"
```

Должны работать `yb1`, `yb2`, `yb3`, `minio`, `api`, `backup-worker-1`, `backup-worker-2`. Проверь три строки `yb_servers()`, три активных tablet server, три master без `LEARNER`, `numReplicas=3` и по одному лидеру с двумя followers у нужных tablets. При старте подожди 30–60 секунд и повтори `Show-CwCluster`. Если RF не 3 или реплик ещё нет, B6 пока не проводи. Проверь `docker compose logs --tail=80 yb2 yb3` и `--join=yb1`. `/health` проверяет SQL и доступность бакета, по нему одному кворум не определить.

📸 **01-api.png** — выполни `Wait-CwApi | ConvertTo-Json` рядом с `git rev-parse HEAD`. В кадре должны читаться `status: ok`, твой `run_id` и SHA. Сохраняй все PNG в `$ev/screenshots`.

<a id="wallet"></a>
## B2–B3. Проведи платёж и проверь повтор

```powershell
$w = Invoke-CwLab wallet wallet | ConvertFrom-Json
$tid = $w.first.transfer_id
$rid = $w.first.receipt.file_id
$w | Select-Object first_http,retry_http,retry_id,before,after,after_retry | Format-List
$w.first | Format-List
$w.ledger | Format-Table
Invoke-RestMethod "$base/transfers/$tid" | ConvertTo-Json -Depth 6 | Tee-Object "$ev/transfer.json"
Invoke-RestMethod "$base/ledger/$tid" | ConvertTo-Json | Tee-Object "$ev/ledger.json"
Invoke-RestMethod "$base/accounts" | ConvertTo-Json | Tee-Object "$ev/accounts.json"
```

Скрипт создаёт два счёта с уникальными именами. Он дважды отправляет одно и то же тело с одним `Idempotency-Key`. Разбери код `wallet()` перед защитой.

| Проверка | Условие успеха |
|---|---|
| Балансы по порядку «отправитель, получатель» | 1000/100 → 975/125 → 975/125. Общая сумма 1100. |
| Повтор | 201 → 200, `$w.retry_id -eq $tid`, ровно один платёж. Статус чека может измениться между ответами. |
| Проводки | DEBIT отправителя и CREDIT получателя по 25.00. Обе строки принадлежат одному `transfer_id`. |

В `app/main.py → transfer` найди `ORDER BY account_id FOR UPDATE`. Одинаковый порядок блокировок снижает риск взаимной блокировки. Баланс проверяется после захвата строк. Два обновления, перевод, обе проводки и запись `files/PENDING` входят в одну SQL-транзакцию. Ошибка до commit отменяет изменения. Уникальность `(run_id,idempotency_key)` защищает от повторной записи.

### Гонка двух списаний

```powershell
Invoke-CwLab retry-race retry-race
$race = Invoke-CwLab race race | ConvertFrom-Json
$race.results | Format-List
$race | Select-Object sender,receivers,balances,posted | Format-List
Invoke-CwSql "SELECT transfer_id,idempotency_key,amount FROM transfers WHERE from_account='$($race.sender)';" | Tee-Object "$ev/race-sql.txt"
```

Два потока ждут общий `Barrier`, затем пытаются отправить по 80 с одного счёта на 100 разным получателям с разными ключами. Нужны 201, 409 `Insufficient balance`, остаток 20, у получателей 80 и 0 в любом порядке, `posted=1`. Для 500 сохрани ошибку и проверь `docker compose logs --tail=80 api`. Это не успешный 409. Повтор после исправления делай на новых счетах.

<a id="receipt"></a>
## B4 и Part A. Докажи целостность чека и обычного файла

```powershell
Invoke-CwLab receipt receipt $tid
$receiptRows = Get-Content "$ev/receipt.jsonl" | ConvertFrom-Json
foreach ($kind in 'original','backup','restored') {
    Invoke-WebRequest "$base/files/$rid/download/$kind" -OutFile "$ev/receipt-$kind.json"
}
$hashes = Get-FileHash -Algorithm SHA256 -Path "$ev/receipt-original.json","$ev/receipt-backup.json","$ev/receipt-restored.json"
$hashes | Select-Object Hash,@{n='Copy';e={Split-Path $_.Path -Leaf}} | Format-Table -AutoSize |
    Out-String -Width 150 | Tee-Object "$ev/receipt-hashes.txt"
if ($hashes.Where({ $_.Hash -ne $receiptRows[0].file.sha256 }).Count) { throw 'Receipt checksum mismatch' }
$receiptRows[-1].receipt | ConvertTo-Json -Depth 5
```

📸 **02-receipt.png** — сам JSON чека с `run_id`, `transfer_id`, `from_account`, `to_account`, суммой и обеими строками `ledger`. Расширь окно, чтобы UUID не обрезались.

В `worker.py` строки ledger сортируются по `direction`, денежная сумма имеет два знака, JSON строится с `sort_keys=True, indent=2`. Путь `originals/<RUN_ID>/receipts/<transfer_id>.json` один и тот же при повторе. Скрипт заново вычисляет ожидаемые байты из API, сверяет скачивание с MinIO и проверяет восстановленную копию. `RECEIPT_READY` означает готовность оригинала. Для бэкапа нужны `BACKED_UP` и `VERIFIED`. После restore статус файла становится `RESTORED`. Начальный статус `PENDING` можно не успеть увидеть.

```powershell
Invoke-CwLab ordinary file
$f = Get-Content "$ev/ordinary.jsonl" | ConvertFrom-Json
$f[0].file | Select-Object run_id,file_id,status,sha256 | Format-List
$f[0].backup_job | Format-List
$f[2] | Select-Object http,backup_present | Format-List
$f[-1] | Select-Object status,identical_bytes | Format-List
$f[-1].hashes | Format-List
aws s3 ls "s3://$($cfg.S3_BUCKET)/backups/$run/" --recursive @s3 | Tee-Object "$ev/s3-backups.txt"
```

📸 **03-file.png** — один кадр с `run_id`, `file_id`, `BACKED_UP`, `VERIFIED`, 404 удалённого оригинала, `RESTORED` и тремя одинаковыми SHA-256. Можно уменьшить масштаб терминала до читаемого размера.

После проверки SHA-256 нового `lab.txt` скрипт удаляет только этот оригинал из MinIO, получает 404 через `head_object`, подтверждает наличие бэкапа, вызывает `POST /files/{id}/restore` и сравнивает байты. Копия возвращается в `restored/`. Не удаляй сам бакет или префикс `backups/`. У `scripts/simulate_loss.py` нет проверки переданного ключа.

<a id="lease"></a>
## B5. Останови worker-1 во время копирования

Вставь блок целиком. Он временно задаёт для Compose задержку 10 с и аренду 15 с через окружение PowerShell. В `.env` остаются рабочие 0 и 15. Пока работают оба воркера, блок ищет задачу, которую первым взял именно worker-1, и принудительно останавливает его. Если первым оказался worker-2, загружается ещё один маленький файл.

```powershell
Wait-CwQueue lease_before | Format-List
$env:WORKER_DELAY_SECONDS = '10'
$env:LEASE_SECONDS = '15'
try {
    docker compose up -d --no-deps --force-recreate backup-worker-1 backup-worker-2
    Confirm-CwExit
    Start-Sleep 4
    $found = $false
    for ($n=1; $n -le 6; $n++) {
        "$run lease $n" | Set-Content "$ev/lease.txt"
        $form = @{file=Get-Item "$ev/lease.txt"}
        $up = Invoke-RestMethod "$base/files?owner_name=Madi" -Method Post -Headers $headers -Form $form
        $fid = $up.file_id
        $until = (Get-Date).AddSeconds(25)
        do {
            Start-Sleep -Milliseconds 200
            $job = (Invoke-RestMethod "$base/files/$fid").backup_job
        } until ($job.status -ne 'PENDING' -or (Get-Date) -gt $until)
        if ($job.status -eq 'RUNNING' -and $job.worker_id -eq 'worker-1') {
            $found = $true
            break
        }
    }
    if (!$found) { throw 'Worker-1 did not claim a job. Wait for queue and repeat.' }
    $q = "SELECT now(),job_id,file_id,status,worker_id,attempts,lease_until,updated_at FROM backup_jobs WHERE file_id='$fid';"
    Invoke-CwSql $q | Tee-Object "$ev/lease-before.txt"
    docker compose stop -t 0 backup-worker-1
    Confirm-CwExit
    Get-Date -Format o | Tee-Object "$ev/lease-stop.txt"
    docker compose ps -a backup-worker-1 | Tee-Object "$ev/lease-stop.txt" -Append
    $until = (Get-Date).AddSeconds(75)
    do {
        Start-Sleep 2
        Invoke-CwSql $q | Tee-Object "$ev/lease-history.txt" -Append
        $job = (Invoke-RestMethod "$base/files/$fid").backup_job
    } until ($job.status -in 'VERIFIED','FAILED' -or (Get-Date) -gt $until)
    docker compose logs --timestamps --tail=80 backup-worker-2 2>&1 |
        Tee-Object "$ev/lease-worker2.log"
    if ($job.status -ne 'VERIFIED' -or $job.worker_id -ne 'worker-2' -or $job.attempts -lt 2) {
        throw 'Lease recovery not confirmed'
    }
} finally {
    $env:WORKER_DELAY_SECONDS = '0'
    docker compose up -d --no-deps --force-recreate backup-worker-1 backup-worker-2
}
Wait-CwQueue lease_after | Format-List
```

Сопоставь один `job_id` из `lease-before.txt` и `lease-history.txt`. В отчёт выпиши время захвата, `lease_until`, остановку, смену владельца и время `VERIFIED`. Ожидается `RUNNING / worker-1 / 1 → RUNNING / worker-2 / 2 → VERIFIED / worker-2 / 2`. Если промежуточное состояние пропущено, покажи последнюю запись и лог worker-2. Сверь `total` до и после. Время БД может быть UTC, локальное время содержит смещение.

Покажи `claim_job` и `process_job`. Взять можно PENDING или RUNNING с истёкшей арендой. Финальный UPDATE требует совпадения `job_id`, `worker_id` , номера попытки и RUNNING. При `rowcount != 1` устаревший владелец откатывает завершение. Повторное копирование объекта возможно. Гарантия относится к смене владельца в БД. Номер attempts защищает и от старого процесса с тем же worker_id.

Если окно оборвалось, снова выполни шаг 3 и `docker compose up -d --force-recreate --no-deps backup-worker-1 backup-worker-2`. Убедись, что `$env:WORKER_DELAY_SECONDS` равен `0`.

<a id="raft"></a>
## B6. Проверь Raft при остановке узлов

### 1. Сними исходное состояние

Во время B6 не создавай счета и не запускай pytest. Сумма балансов сравнима только при неизменном наборе счетов. Работай на своём локальном стенде. Весь блок с `try/finally` вставляй за один раз. Если терминал закрылся во время сбоя, восстанови окружение шагом 3 и сразу выполни `docker compose start yb2 yb3`.

```powershell
Show-CwCluster | Tee-Object "$ev/raft-ready.txt"
function Test-CwWrites([string]$name) {
    $rows = Get-Content "$ev/$name-probe.jsonl" | ConvertFrom-Json | Where-Object key
    $keys = ($rows | ForEach-Object {
        if ($_.key -notmatch '^db-[A-Za-z0-9-]+$') { throw 'Unexpected key' }
        "'$($_.key)'"
    }) -join ','
    Invoke-CwSql "SELECT idempotency_key,transfer_id,amount,created_at FROM transfers WHERE run_id='$run' AND idempotency_key IN ($keys) ORDER BY created_at;" |
        Tee-Object "$ev/$name-committed.txt"
    $rows | Where-Object { $_.http -notin 200,201 } | Format-Table utc,key,http,error,ms -AutoSize
}
```

Открой [YugabyteDB UI](http://127.0.0.1:15433) и найди представление Tablets для таблицы кошелька. Выбери tablet, где `Leader-IP` равен `yb2:9100`. Запиши таблицу и полный Tablet-UUID. Если интерфейс показывает только сводку, проверь конкретный tablet через `list_tablets` из `Show-CwCluster`. Порт 7000 на хост здесь не опубликован. Блок ниже дополнительно сохраняет страницу таблицы из внутреннего master UI без публикации портов. В первой строке поставь имя выбранной таблицы из `raft-ready.txt`. Используй тот же терминал для следующего блока.

```powershell
$tableName = 'accounts'
$list = docker compose exec -T yb1 bin/yb-admin --master_addresses yb1:7100,yb2:7100,yb3:7100 list_tables include_table_id
$line = $list | Where-Object { $_.StartsWith("yugabyte.$tableName ") } | Select-Object -First 1
if (!$line -or $line -notmatch '([a-f0-9]{32})\s*$') { throw 'Check table name and list_tables' }
$tableId = $Matches[1]
function Save-CwTable([string]$label) {
    docker compose exec -T api python -c "import urllib.request as u; print(u.urlopen('http://yb1:7000/table?id=$tableId',timeout=8).read().decode())" |
        Set-Content "$ev/$label.html"
    Confirm-CwExit
    "$ev/$label.html"
}
Save-CwTable before-table
```

Открой сохранённый `before-table.html` в браузере и найди секцию Tablets с `LEADER`. Внешний вид может быть упрощён без стилей. Ссылки с именами `yb1` и `yb2` доступны только внутри сети Compose.

📸 **04-raft-before.png** — вид Tablets до сбоя. Включи таблицу, конкретный Tablet-UUID и лидера, желательно yb2. Сохрани текстовый вывод рядом. Если ни один из изучаемых tablets не был на yb2, так и запиши.

### 2. Останови один узел во время работы

Блок запускает клиент в фоне. Он отправляет до 90 переводов по 1.00 с паузой 0,5 с и тайм-аутом 6 с на запрос, сохраняет время, ключ, HTTP или ошибку. Это отдельный эксперимент. Нагрузочный тест B9 использует штатный скрипт. Когда появится приглашение `Capture the tablet view`, обнови вкладку UI или открой `down-table.html` и только после снимка нажми Enter.

📸 **05-raft-down.png** — во время паузы покажи тот же Tablet-UUID и фактического лидера при остановленном yb2. Если смена ещё не видна, подожди несколько секунд и обнови. При недоступности UI сохрани ошибку и вывод `one-down.txt`.

```powershell
$from = $w.first.from_account
$to = $w.first.to_account
Wait-CwQueue one_before
Show-CwCluster | Tee-Object "$ev/one-before.txt"
$log = "$ev/one-probe.jsonl"
if (Test-Path $log) { throw 'Choose a new log name for a repeat' }
$stream = Start-Job -WorkingDirectory $PWD.Path -ArgumentList $from,$to,$log -ScriptBlock {
    param($sender,$receiver,$outFile)
    docker compose exec -T api python -m scripts.final_lab probe $sender $receiver 90 |
        ForEach-Object { Add-Content -LiteralPath $outFile -Value $_ }
    if ($LASTEXITCODE) { throw 'Probe failed' }
}
$limit = (Get-Date).AddSeconds(25)
while (!(Test-Path $log) -and (Get-Date) -lt $limit) { Start-Sleep 1 }
if (!(Test-Path $log)) { Receive-Job $stream; throw 'No traffic' }
Start-Sleep 3
Get-Content $log -Tail 2
try {
    Get-Date -Format o | Tee-Object "$ev/one-events.txt"
    docker compose stop yb2
    Confirm-CwExit
    Get-Date -Format o | Tee-Object "$ev/one-events.txt" -Append
    Start-Sleep 6
    Show-CwCluster | Tee-Object "$ev/one-down.txt"
    try { Save-CwTable down-table } catch { Write-Warning 'Use UI and one-down.txt' }
    Get-Content $log -Tail 4
    Read-Host 'Capture the tablet view, then press Enter to start yb2'
} finally {
    docker compose start yb2
    Get-Date -Format o | Tee-Object "$ev/one-events.txt" -Append
}
Receive-Job $stream -Wait -AutoRemoveJob
Get-Content $log | ConvertFrom-Json | Where-Object key | Group-Object http,error | Select-Object Count,Name
```

В `one-events.txt` записаны моменты начала остановки, окончания остановки и запуска. Сопоставь их с UTC в `one-probe.jsonl`. `yb_servers()` и heartbeat могут некоторое время показывать остановленный сервер. Для подтверждения сбоя есть ещё `docker compose ps -a`. Новый лидер не обязан совпасть со старым после запуска.

### 3. Полностью восстанови кластер

```powershell
Wait-CwApi | Format-List
Show-CwCluster | Tee-Object "$ev/one-recovered.txt"
Wait-CwQueue one_after | Format-List
Test-CwWrites one
```

Проверь условия B1 ещё раз, включая три активных узла, RF3, leader и две реплики. Убедись, что вернулись успешные записи. В `one_before.jsonl` и `one_after.jsonl` должны совпасть `accounts` и `total`, `invalid_ledger` должен быть пустым. Только после этого переходи к потере большинства.

### 4. Останови два узла

```powershell
Wait-CwQueue two_before
try {
    Get-Date -Format o | Tee-Object "$ev/two-events.txt"
    docker compose stop yb2 yb3
    Confirm-CwExit
    docker compose ps -a | Tee-Object "$ev/two-events.txt" -Append
    Get-Date -Format o | Tee-Object "$ev/two-events.txt" -Append
    Invoke-CwLab two-probe probe $from $to 2
} finally {
    docker compose start yb2 yb3
    Get-Date -Format o | Tee-Object "$ev/two-events.txt" -Append
}
Start-Sleep 20
Wait-CwApi | Format-List
Show-CwCluster | Tee-Object "$ev/two-recovered.txt"
Wait-CwQueue two_after | Format-List
Test-CwWrites two
Invoke-CwLab recovered-write probe $from $to 1
Wait-CwQueue recovered | Format-List
```

У RF3 большинство — 2 из 3 реплик **каждого tablet**. С одной репликой новые записи по этому tablet подтвердить нельзя. Отдельно существует лидер группы masters, отвечающей за метаданные. Строка `LEADER` в `list_all_masters` не говорит, где лидер таблицы счетов.

**Тайм-аут оставляет исход неизвестным.** Во временной проверке оба клиента получили `ReadTimeout`, а после возврата узлов строки нашлись по ключам. Поэтому запиши отдельно ответы в момент сбоя и фактически найденные после восстановления операции. Повтори `Test-CwWrites two` через 30 секунд, если запросы ещё могут выполняться. `created_at` не является точным временем commit. Для повтора одного платежа используй прежний ключ. Не подставляй успешный код из последующего теста в строку отказа.

В отчёт перенеси таблицу с собственными числами. Раздели запросы на фазы по времени начала и ответа, отдельно пометь пересекающие границу.

| Фаза | Время и длительность | Tablet-UUID и лидер | HTTP, ошибки, задержка | Сколько записей найдено по ключам | Сумма и ошибки ledger |
|---|---|---|---|---|---|
| 3 из 3 до остановки | | | | | |
| yb2 выключен | | | | | |
| yb2 вернулся | | | | | |
| yb2 и yb3 выключены | | | | | |
| Оба вернулись | | | | | |

<a id="tests"></a>
## B7. Сверь баланс и запусти семь тестов

```powershell
Get-ChildItem "$ev/*_before.jsonl","$ev/*_after.jsonl" | ForEach-Object {
    $r = Get-Content $_.FullName | ConvertFrom-Json
    [pscustomobject]@{test=$_.BaseName; accounts=$r.accounts; total=$r.total; bad=$r.invalid_ledger.Count}
} | Sort-Object test | Format-Table
Invoke-CwSql "SELECT run_id,count(*) AS accounts,sum(balance) AS total,min(balance) AS minimum FROM accounts WHERE run_id='$run' GROUP BY run_id;" | Tee-Object "$ev/balances.txt"
Invoke-CwLab reconciliation audit
docker compose exec -T api pytest -q tests/test_integration.py 2>&1 | Tee-Object "$ev/pytest.txt"
Confirm-CwExit
Wait-CwQueue after_tests | Format-List
```

`audit()` использует LEFT JOIN, чтобы увидеть даже перевод без единой проводки. Он проверяет сумму, направление, счёт каждой стороны и нулевой итог. Норма — `invalid_ledger=[]`, `minimum>=0`, `no_receipt=0` и после завершения очереди `unfinished=0`. Сравнивай `total` внутри каждой пары «до/после». Pytest создаёт новые счета с начальным балансом, поэтому после него общая сумма меняется.

Нужны **7 passed**. Отдельный тест проверяет отказ для 1.005 (422) и совпадение 1.01 в POST и GET. После удаления оригинала API возвращает 404, скачивание backup и restored даёт 200. Остальные проверки охватывают здоровье, повтор, две проводки, нехватку средств, резервирование чека и потерю/restore файла. Предупреждения сохрани. Если видишь 201 вместо 200, проверь версию `app/main.py` в клоне и пересборку API. Если истекли 45 с ожидания файла, проверь задержку воркеров, очередь и логи. Не меняй ожидаемые ответы ради зелёного вывода.

<a id="deploy"></a>
## B8. Разверни `final-release` и докажи сохранность данных

### 1. Отметь проверенный код и разверни его из тега

Убедись, что B1–B7 выполнены, итоговые проверки прошли и все узлы восстановлены. Останови другие запросы. Запускай из `.demo/release`. У этого локального клона `origin` указывает на исходную папку проекта. Команды создают тег в исходном репозитории и получают его в чистом клоне. Если тег уже есть, блок проверит его SHA. Ничего не отправляется на GitHub.

```powershell
if ((Get-Location).Path -ne $release) { throw 'Run step 3 from the original project root' }
$tested = Get-Content "$ev/commit.txt"
if ((git rev-parse HEAD) -ne $tested -or (git status --porcelain)) { throw 'Check the test checkout' }
git -C "$root" diff --exit-code $tested -- app scripts tests docker-compose.yml Dockerfile requirements.txt .env.example .dockerignore
Confirm-CwExit
if (!(git -C "$root" tag --list final-release)) {
    git -C "$root" tag -a final-release $tested -m "Campus Wallet final deployment"
    Confirm-CwExit
}
if ((git -C "$root" rev-parse 'final-release^{commit}') -ne $tested) {
    throw 'Existing final-release points to different code. Check git show final-release.'
}
git fetch origin tag final-release
Confirm-CwExit
git switch --detach final-release
Confirm-CwExit
if ((git rev-parse HEAD) -ne $tested) { throw 'Unexpected release commit' }
git describe --tags --exact-match | Tee-Object "$ev/deployment-tag.txt"
docker compose --profile cluster up -d --build
Confirm-CwExit
Wait-CwApi | Format-List
Show-CwCluster | Tee-Object "$ev/deployed-cluster.txt"
```

Проверь `final-release`, прежний RUN_ID, семь работающих контейнеров и здоровый кластер. В клоне уже лежит локальный `.env` из шага 2. Повторно копировать шаблон поверх него не нужно.

### 2. Сравни данные до и после пересоздания контейнеров

```powershell
git status --short
git describe --tags --exact-match
$env:COMPOSE_PROJECT_NAME
function Save-CwState([string]$label) {
    $a = Invoke-RestMethod "$base/accounts"
    $t = Invoke-RestMethod "$base/transfers/$tid"
    $f = Invoke-RestMethod "$base/files/$rid"
    $l = Invoke-RestMethod "$base/ledger/$tid"
    Invoke-WebRequest "$base/files/$rid/download/backup" -OutFile "$ev/$label-backup.json"
    $hash = (Get-FileHash "$ev/$label-backup.json" -Algorithm SHA256).Hash
    if ($hash -ne $f.file.sha256 -or $t.transfer_id -ne $tid -or $l.Count -ne 2) { throw 'Persistence check failed' }
    [ordered]@{accounts=$a;transfer=$t;file=$f;ledger=$l;backup_hash=$hash} |
        ConvertTo-Json -Depth 8 | Set-Content "$ev/$label.json"
}
Wait-CwQueue deploy_before | Format-List
Save-CwState before
docker volume ls --filter "label=com.docker.compose.project=$env:COMPOSE_PROJECT_NAME" |
    Tee-Object "$ev/volumes.txt"
docker compose --profile cluster down
Confirm-CwExit
docker compose --profile cluster up -d --build
Confirm-CwExit
Wait-CwApi | ConvertTo-Json | Tee-Object "$ev/redeploy-health.json"
Save-CwState after
$diff = Compare-Object (Get-Content "$ev/before.json") (Get-Content "$ev/after.json") -SyncWindow 0
if ($diff) { $diff; throw 'Investigate changes' }
"Persisted $run $tid $rid" | Tee-Object "$ev/redeploy.txt"
Show-CwCluster | Tee-Object "$ev/redeploy-cluster.txt"
```

В `volumes.txt` нужны `yb1-data`, `yb2-data`, `yb3-data` и `minio-data` с общим префиксом. Сравниваются счета, старый платёж, ledger, карточка файла и SHA-256 фактически скачанного бэкапа. Если после одновременного старта ещё идёт выбор лидеров, дождись трёх узлов и повтори проверку после `up`, сохранив исходный `before.json`.

```powershell
$smoke = Invoke-CwLab smoke-payment wallet | ConvertFrom-Json
Invoke-CwLab smoke-receipt receipt $smoke.first.transfer_id
Invoke-CwLab smoke-file file
Wait-CwQueue smoke_done | Format-List
docker compose logs --timestamps --tail=25 api backup-worker-1 backup-worker-2 2>&1 |
    Tee-Object "$ev/deployment.log"
```

Для B8 приложи SHA, проект, конфигурацию без секретов, список семи сервисов и четырёх томов, `before.json`, `after.json`, `redeploy-health.json`, `redeploy.txt`, `smoke-*` и выдержки логов. Том помогает при замене контейнера. Потеря диска хоста может уничтожить и оригинал, и бэкап.

<a id="load"></a>
## B9. Измерь нагрузку на трёх уровнях

Все узлы работают, воркеров два, задержка 0, lease 15. Закрой лишние приложения. Ни один другой клиент не должен менять счёт. Используется первый отправитель из B2. У него должно остаться не менее 150.00. Если денег мало, создай новую пару через `$w = Invoke-CwLab funded wallet | ConvertFrom-Json`. Не изменяй балансы вручную в SQL.

```powershell
$from = $w.first.from_account
$to = $w.first.to_account
function Get-CwBalance {
    $a = (Invoke-RestMethod "$base/accounts") | Where-Object account_id -eq $from
    [decimal]::Parse($a.balance, [cultureinfo]::InvariantCulture)
}
if ((Get-CwBalance) -lt 150) { throw 'Use fresh funded test accounts' }
$table = foreach ($c in 1,5,10) {
    $before = Get-CwBalance
    $opts = @('-e','API_URL=http://127.0.0.1:8000','-e',"SENDER_ID=$from",
              '-e',"RECEIVER_ID=$to",'-e','REQUEST_COUNT=50','-e',"CONCURRENCY=$c")
    $raw = docker compose exec -T @opts api python scripts/load_transfers.py 2>&1 |
        Tee-Object "$ev/load-$c.txt"
    Confirm-CwExit
    $metrics = (@($raw)[-1] -replace "'",'"') | ConvertFrom-Json
    $after = Get-CwBalance
    $check = Wait-CwQueue "after_load_$c"
    [pscustomobject]@{
        clients=$c; requests=$metrics.requests; seconds=$metrics.seconds
        rps=$metrics.requests_per_second; median_ms=$metrics.median_ms
        p95_ms=$metrics.p95_ms; errors=$metrics.errors; debited=($before-$after)
        total=$check.total
    }
}
$table | Format-Table
$table | Export-Csv "$ev/load.csv" -NoTypeInformation -UseCulture
```

Штатный `scripts/load_transfers.py` отправляет 50 запросов на уровень, по 1.00, с новым UUID для каждого запроса. Свежий `ADMIN_TOKEN` ему уже доступен в контейнере. Расход по счёту должен соответствовать подтверждённым платежам, а общая сумма сохраняться. Разбери любое расхождение или ошибку. При сетевом исключении скрипт может закончиться без итоговой строки. Сохрани лог сбоя отдельно, восстанови стенд и повтори уровень в тех же условиях.

Открой `load.csv` в Excel. Выбери `clients` и `rps` → «Вставка» → «Гистограмма с группировкой». Подпиши X «Одновременные клиенты», Y «Запросов/с». Добавь на слайд таблицу с `median_ms`, `p95_ms` и `errors`. RPS скрипта включает HTTP-ошибки. Он измеряет время HTTP-перевода, в него не входит ожидание VERIFIED. Сравнивай уровни с одинаковым числом запросов и настройками. Возможное ограничение — все клиенты конкурируют за одну пару строк.

<a id="submission"></a>
## 4. Собери пакет сдачи

### Manifest и журнал вклада

Из каталога релиза выполни блок. Он сохранит старый manifest под отдельным именем, соберёт версии и запросит короткие итоги. Введи свои данные и результаты из файлов, включая ошибки. Не вставляй секреты.

```powershell
$manifest = Join-Path $root 'evidence/run_manifest.txt'
$oldManifest = Join-Path $root 'evidence/run_manifest_endterm.txt'
if (!(Test-Path $oldManifest)) { Copy-Item $manifest $oldManifest }
$os = (Get-CimInstance Win32_OperatingSystem).Caption
$cpu = (Get-CimInstance Win32_Processor | Select-Object -First 1).Name
$ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB,1)
$sha = git rev-parse HEAD
$finish = Get-Date -Format o
$student = Read-Host 'Full name and student ID'
$worker = Read-Host 'B5: job ID, attempts, timing, result'
$dbResult = Read-Host 'B6: 1 down, 2 down, recovery and reconciliation'
$smokeResult = Read-Host 'B8: health, transfer ID, backup and restore'
$limits = Read-Host 'Additional limitations and observed failures'
@(
    "STUDENT=$student"
    "RUN_ID=$run"
    "GIT_REPOSITORY=$(Read-Host 'Repository URL without credentials')"
    "FINAL_COMMIT=$sha"
    "FINAL_TAG=final-release"
    "ENDTERM_TAG=endterm-pre-defense"
    "HOST=$os / $cpu / $ram GB"
    "DOCKER=$(docker version --format '{{.Server.Version}}')"
    "COMPOSE=$(docker compose version)"
    "COMPOSE_PROJECT=$env:COMPOSE_PROJECT_NAME"
    "MINIO_ENDPOINT=http://127.0.0.1:9000"
    "S3_BUCKET=$($cfg.S3_BUCKET)"
    "TEST_STARTED=$(Get-Content "$ev/start.txt")"
    "TEST_FINISHED=$finish"
    "INTEGRATION=$(Get-Content "$ev/pytest.txt" -Tail 1)"
    "WORKER_RECOVERY=$worker"
    "DB_FAILURE=$dbResult"
    "SMOKE=$smokeResult"
    "REDEPLOY=$(Get-Content "$ev/redeploy.txt")"
    "SETTINGS=two workers, delay 0s, lease 15s, B5 delay 10s"
    "LIMITATIONS=One host, shared MinIO disk, asynchronous receipts. $limits"
    "LOAD=50 x 1.00 per level"
    Get-Content "$ev/load-1.txt","$ev/load-5.txt","$ev/load-10.txt"
) | Set-Content "$ev/run_manifest.txt"
Copy-Item "$ev/run_manifest.txt" $manifest -Force
docker compose images | Set-Content "$ev/images.txt"
docker compose exec -T api python --version | Set-Content "$ev/python.txt"
docker compose exec -T api pip freeze | Set-Content "$ev/packages.txt"
Get-Content $manifest
Set-Location -LiteralPath $root
git log --date=iso-strict --format='%h %ad %an %s' | Set-Content "$ev/history.txt"
```

В `WORKLOG.md` по ходу работы веди строки «дата → что сделал лично → коммит или файл результата → обнаруженная проблема и решение». Отметь, что взял из Part C, как проверял изменения и где помог ИИ. Для примера подойдёт формулировка «ИИ помог сверить задание с репозиторием, подготовить сценарии проверок и исправление HTTP-статуса». Добавь только то, что соответствует фактической работе. Не приписывай себе написание всего эталона.

### Отчёт на 5–7 страниц

Создай отдельный `report/Kenzhebayev_Madi_Final_Report.docx`. Используй старый отчёт для оформления. Все новые числа возьми из `evidence/final/<RUN_ID>/`. Практичная структура на семь страниц приведена ниже.

| Стр. | Что написать и откуда взять данные |
|---|---|
| 1 | Цель, RUN_ID, SHA, окружение и схема «клиент → FastAPI → YSQL, workers ↔ YSQL и MinIO». Покажи три узла, два воркера, четыре тома. |
| 2 | Порядок SQL-операций, rollback, блокировки, уникальность, результаты `wallet.jsonl`, `race.jsonl` и `ledger.json`. |
| 3 | Отдельно обычный файл и чек. Статусы, пути, SHA-256, 404, восстановление, граница транзакции. Приложи соответствующие кадры. |
| 4 | Временная шкала lease и таблица B6, сравнение одного Tablet-UUID на двух снимках. Укажи кворум и реальные тайм-ауты. |
| 5 | Сверка сумм, ошибки проводок, семь тестов, методика нагрузки, три строки результатов и график. |
| 6 | Развёртывание из тега, проверка сохранности, ограничения, вклад, помощь ИИ и источники. |
| 7 | Приложение с полями фактического `run_manifest.txt`, включая SHA развёрнутого коммита. |

Укажи приложенный Full Lab Tutorial, разделы Part A–D и фактически использованные источники. В документе предложены [YugabyteDB Docker](https://docs.yugabyte.com/stable/quick-start/docker/), [масштабирование YugabyteDB](https://docs.yugabyte.com/stable/develop/tutorials/build-and-learn/chapter2-scaling-with-yugabytedb/) и [MinIO](https://docs.min.io/).

### Презентация на 12 слайдов

Сохрани новый `report/slides/Kenzhebayev_Madi_Final_Slides.pptx`. Порядок соответствует B9. На титуле покажи тот же RUN_ID и SHA. Для десяти слайдов объедини 3 с 6 и 11 с 12.

1. Проблема, цель и идентификаторы запуска.
2. Архитектура с границей SQL-транзакции.
3. Обычный файл, SHA-256, потеря и restore.
4. Кошелёк, два баланса и пара проводок.
5. Повтор ключа и гонка двух платежей.
6. Детерминированный JSON чека и проверенный бэкап.
7. Один job, два воркера, время аренды и attempts.
8. RF3, конкретный tablet до и после сбоя, отказ двух узлов, восстановление.
9. Git-тег, Compose, локальная сеть, секреты без значений и тома.
10. Pytest и график RPS с таблицей задержек и ошибок.
11. Ограничения одного хоста, общего хранилища и асинхронного чека.
12. Личный вклад и главный вывод из измерений.

### Финальная проверка Git

В исходном репозитории добавь в README путь к финальным результатам. Просмотри логи, снимки и обе копии manifest перед публикацией. Если репозиторий публичный, учитывай, что в manifest есть студенческий ID. Полную версию можно передать преподавателю приватно, а публичную обезличить. HTML из внутреннего UI оставь локально, если достаточно PNG и текстового вывода. Не публикуй полный `docker inspect` или дамп переменных среды.

```powershell
git status --short
git check-ignore .env .demo/release/.env
git rev-parse 'final-release^{commit}'
Get-Content evidence/run_manifest.txt
$source = Get-Content "$ev/commit.txt"
git diff --exit-code $source final-release -- app scripts tests docker-compose.yml Dockerfile requirements.txt .env.example .dockerignore
Confirm-CwExit
```

В manifest, отчёте и презентации указывай один SHA проверенного кода из `commit.txt`. В RUN03 это `a5af00c`. Тег `final-release` включает также материалы сдачи, поэтому SHA упаковки отличается. Пустой diff выше подтверждает совпадение исходников. Для нового прогона прямо с тега оба SHA совпадут.

```powershell
git add -- README.md WORKLOG.md evidence/run_manifest.txt evidence/run_manifest_endterm.txt
git add -- "evidence/final/$run" ':(exclude)**/*.html'
git add -- report/Kenzhebayev_Madi_Final_Report.docx report/slides/Kenzhebayev_Madi_Final_Slides.pptx
git diff --cached --stat
git diff --cached --name-only
```

Проверяй локальные коммиты и тег в корне проекта. Этот прогон остаётся на компьютере. Для уже собранных материалов повторный коммит не нужен.

```powershell
git log --oneline --decorate -15
git rev-parse 'final-release^{commit}'
git status -sb
```

Результат `rev-parse` указывает на коммит с полным пакетом. Для проверки существующего RUN03 используй сравнение из README. На GitHub этих коммитов и тега нет. Для локальной передачи всей истории подойдёт Git bundle, для файлов без истории используй `git archive` ветки `main`. В отчёте и manifest есть студенческий номер. Не включай в архив `.env` и `.demo`.

<a id="defense"></a>
## 5. Демонстрация за 10 минут, затем слайды и viva

Перед выступлением открой релиз через шаг 3. Подними стек командой `docker compose --profile cluster up -d`, проверь семь сервисов и заранее открой UI, код, логи и слайды. Дай кластерам время прогреться. Для демонстрации используй отдельную папку вывода, чтобы сохранить результаты отчёта.

```powershell
$ev = Join-Path $root ('.demo/live-' + (Get-Date -Format yyyyMMdd-HHmmss))
New-Item -ItemType Directory -Path $ev | Out-Null
Wait-CwApi | Format-List
git rev-parse HEAD
```

| Время | Что показать |
|---|---|
| 0–1 мин | API, RUN_ID, SHA, архитектуру и семь сервисов. |
| 1–3 мин | Выполни первый блок B2. Покажи исходный платёж, две проводки, баланс. Скрипт уже сделал один повтор. |
| 3–4 мин | Отправь ещё один повтор вручную по блоку ниже. Сравни UUID, балансы и проводки. |
| 4–6 мин | Покажи B4, JSON чека, оригинал и бэкап в MinIO, SHA-256. Удали только новый тестовый оригинал через блок обычного файла и покажи restore. |
| 6–7 мин | B5 целиком. Во время ожидания объясни lease и смену владельца. |
| 7–9 мин | Покажи исходный tablet, останови один узел, отправь пробные платежи, верни узел. Потерю двух покажи по сохранённым замерам. |
| 9–10 мин | После полного восстановления выполни только B8.2, открой тот же платёж. Кратко назови результаты нагрузки, ограничение и свой вклад. Затем переходи к слайдам. |

**Ручной повтор после B2.** Не запускай `wallet` второй раз для этого показа. Он создаст новую пару счетов и новый ключ. Этот блок повторяет прежнее тело и ключ через HTTP.

```powershell
$body = @{
    from_account = $w.first.from_account
    to_account = $w.first.to_account
    amount = $w.first.amount
} | ConvertTo-Json
$retryHeaders = $headers + @{'Idempotency-Key'=$w.first.idempotency_key}
$again = Invoke-RestMethod "$base/transfers" -Method Post -ContentType 'application/json' -Body $body -Headers $retryHeaders -StatusCodeVariable retryCode
[pscustomobject]@{HTTP=$retryCode; First=$tid; Retry=$again.transfer_id; Same=($tid -eq $again.transfer_id)} | Format-List
(Invoke-RestMethod "$base/accounts") | Where-Object { $_.account_id -in @($w.first.from_account,$w.first.to_account) } | Format-Table
(Invoke-RestMethod "$base/ledger/$tid") | Format-Table
```

Ожидай 200, `Same=True`, 975.00 и 125.00 на двух созданных счетах, две проводки по 25.00. Для показа чека открой [MinIO](http://127.0.0.1:9001) заранее и найди ключи `original_key` и `backup_key` из `receipt.jsonl`. Не показывай вход и секреты на проекторе.

Сокращённый живой опыт для одного узла после B5. Заранее выбери tablet и открой страницу из B6.

```powershell
Show-CwCluster | Tee-Object "$ev/live-before.txt"
try {
    docker compose stop yb2
    Invoke-CwLab live-payments probe $w.first.from_account $w.first.to_account 3
    Show-CwCluster | Tee-Object "$ev/live-down.txt"
} finally {
    docker compose start yb2
}
Start-Sleep 20
Wait-CwApi | Format-List
Show-CwCluster | Tee-Object "$ev/live-back.txt"
Wait-CwQueue live_done | Format-List
```

### Вопросы viva и маленькие изменения

| Вопрос | Куда смотреть и как ответить |
|---|---|
| Что будет при сбое после списания до commit? | `app/main.py → transfer`. Оба баланса, перевод, ledger и pending-файл входят в одну транзакцию. Незавершённая транзакция откатится. |
| Почему повтор безопасен? | Поиск пары RUN_ID и ключа, уникальное ограничение в `schema.sql`, rollback при конфликте. Статус повтора меняется на 200. При нехватке средств после ожидания блокировки сервер повторно ищет уже выполненный платёж. Прогони retry-race для одновременного повтора. |
| Чек и платёж фиксируются вместе? | Вместе с переводом фиксируется запись о будущем чеке. Объект в MinIO создаёт worker позже. При сбое повторяет запись по стабильному ключу. |
| Почему двух воркеров достаточно для демонстрации? | Один останавливается после claim. Второй видит истёкший lease. Покажи условие UPDATE и проверку числа обновлённых строк. |
| Почему один узел можно потерять? | При RF3 у конкретного tablet остаются две голосующие реплики из трёх. Multi-host URL помогает найти SQL endpoint, но не восстанавливает большинство. |
| Как изменить лимит файла? | В отдельной рабочей копии измени `MAX_FILE_BYTES`, пересобери API, проверь ровно лимит и лимит + 1 байт, ожидается 201 и 413. |
| Как изменить лимит перевода? | `TransferIn.amount` в `app/main.py`. Измени `le`, проверь граничное значение на счёте с достаточными средствами и превышение с ответом 422. |
| Как изменить время аренды? | `LEASE_SECONDS` из Compose читает `app/config.py`. Пересоздай оба воркера и посмотри разницу между `updated_at` и `lease_until` сразу после claim. |

Перед уходом останови свой стек через `docker compose --profile cluster stop` из релизного каталога с тем же `COMPOSE_PROJECT_NAME`. Тома останутся на месте.
