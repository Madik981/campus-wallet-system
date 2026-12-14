# Campus Wallet · демонстрация за 10 минут

Это сценарий для готового стенда Мади. Открой **PowerShell 7** в корне проекта и оставь это окно открытым до конца показа. Команды выполняй по одной строке. Для развёртывания на другом ПК или повторения замеров см. [полную инструкцию](FINAL_GUIDE_RU.md).

## До защиты

Запусти Docker Desktop за несколько минут до показа. Открой [презентацию](report/slides/Kenzhebayev_Madi_Final_Slides.pptx) и [папку с доказательствами](evidence/final/CWFB-MADI-RUN03/). Снимки и логи уже сохранены. Новая демонстрация добавит в локальную БД тестовые счета и переводы, поэтому итоговые счётчики вырастут. Числа отчёта относятся к сохранённому прогону 14 декабря. До подключения проектора войди в [MinIO](http://127.0.0.1:9001) и открой бакет. Не показывай пароль, автозаполнение и настройки ключей. Для репетиции включи секундомер. Цель — 10 минут, включая ожидание старта БД.

```powershell
$ev = Resolve-Path evidence/final/CWFB-MADI-RUN03
git rev-parse 'final-release^{commit}'
$source = Get-Content "$ev/commit.txt"
git diff --exit-code $source final-release -- app scripts tests docker-compose.yml Dockerfile requirements.txt .env.example .dockerignore
git rev-parse HEAD
docker compose --profile cluster up -d
docker compose ps
$api = 'http://127.0.0.1:8000'
$cfg = ConvertFrom-StringData -StringData (Get-Content .env -Raw)
$headers = @{'X-Admin-Token'=$cfg.ADMIN_TOKEN}
$masters = 'yb1:7100,yb3:7100'
Invoke-RestMethod "$api/health"
docker compose exec -T yb1 bin/yb-admin --master_addresses $masters list_all_tablet_servers
docker compose exec -T api python -m scripts.final_lab audit
```

В клоне на теге два вывода rev-parse совпадают. SHA исходников измерений начинается с `a5af00c`. Покажи пустой diff с тегом, на котором добавлены материалы сдачи. Для ZIP без истории пропусти команды Git. В ответе API должны быть `ok` и `CWFB-MADI-RUN03`, у всех трёх серверов статус `ALIVE`. Два адреса в `$masters` нужны для связи с кластером даже при остановленном yb2. Если API только запускается, подожди и повтори последние три команды. При проблемах смотри `docker compose logs --tail 30 api backup-worker-1 backup-worker-2`. Не выводи `.env`, `$cfg` и `$headers` на проектор. В начале показа назови RUN_ID и SHA. На слайде 2 проследи путь от клиента через API к YSQL и от воркеров к MinIO.

## 0–2 мин · платёж и повтор

```powershell
$w = docker compose exec -T api python -m scripts.final_lab wallet | ConvertFrom-Json
$tid = $w.first.transfer_id
$fid = $w.first.receipt.file_id
$w.first
$w | Format-List first_http,retry_http,retry_id,before,after,after_retry
$tid -eq $w.retry_id
$w.ledger | Format-Table
```

Клиент создал счета с 1 000 и 100, отправил 25 и повторил тот же запрос. Покажи HTTP 201 и 200, одинаковый UUID, остатки 975 и 125, DEBIT и CREDIT по 25. В `app/main.py` покажи блокировку двух строк по ID и одну транзакцию для балансов, перевода, проводок и будущего чека. Файл появляется позже. Отдельный опыт с откатом записан в `rollback.txt`.

Чтобы преподаватель увидел повтор вручную, используй тот же ключ. Второй запуск `wallet` создаст новые счета.

```powershell
$body = $w.first | Select-Object from_account,to_account,amount | ConvertTo-Json
$h = $headers + @{'Idempotency-Key'=$w.first.idempotency_key}
$again = Invoke-RestMethod "$api/transfers" -Method Post -Headers $h -Body $body -ContentType application/json -StatusCodeVariable code
$code
$again.transfer_id -eq $tid
```

## 2–4 мин · конкуренция, чек и обычный файл

```powershell
$race = docker compose exec -T api python -m scripts.final_lab race | ConvertFrom-Json
$race.results | Format-Table key,http
$race | Format-List posted,balances
$r = docker compose exec -T api python -m scripts.final_lab receipt $tid | ConvertFrom-Json
$r[-1].receipt | ConvertTo-Json -Depth 5
$r[0].backup_job
$r[1] | Format-List original_key,backup_key
$r[-2].hashes | Format-List
```

**Покажи оба объекта в MinIO.** Открой в бакете путь из original_key, затем путь из backup_key. На экране должны быть видны один RUN_ID и UUID платежа в именах файлов. Покажи размер и сравни SHA-256 оригинала, бэкапа и восстановленной копии в PowerShell. ETag для этой проверки не используй.

```powershell
$f = docker compose exec -T api python -m scripts.final_lab file | ConvertFrom-Json
$f[2] | Format-List http,api_http,backup_present
$f[-1] | Format-List status,identical_bytes
$f[-1].hashes
```

Из двух попыток потратить по 80 со счёта в 100 проходит одна. Ответы 201 и 409, остаток 20. Для одновременного повтора одного ключа покажи `docker compose exec -T api python -m scripts.final_lab retry-race`.

В JSON чека есть RUN_ID и две проводки. Порядок ключей, порядок проводок и формат сумм фиксированы. У чека и восстановленной копии совпадают SHA-256. Команда `file` удаляет только оригинал нового тестового lab.txt после проверки его бэкапа. Покажи 404, затем RESTORED и совпадение байтов.

## 4–6 мин · остановка воркера во время копирования

Дождись `unfinished = 0`. Оба воркера получат задержку 10 секунд и аренду на 15 секунд.

```powershell
docker compose exec -T api python -m scripts.final_lab audit
$env:WORKER_DELAY_SECONDS = '10'
$env:LEASE_SECONDS = '15'
docker compose up -d --no-deps --force-recreate backup-worker-1 backup-worker-2
Start-Sleep 4
$form = @{file=Get-Item "$ev/lease.txt"}
```

Выполни следующие строки подряд. Если ещё `PENDING`, повтори две последние строки. Если уже `VERIFIED`, начни этот блок заново.

```powershell
$u = Invoke-RestMethod "$api/files?owner_name=Madi" -Method Post -Headers $headers -Form $form
$url = "$api/files/" + $u.file_id
Start-Sleep 2
$job = (Invoke-RestMethod $url).backup_job
$job
```

При **RUNNING, attempts 1** сразу останови владельца, указанного в ответе. Им может оказаться любой из двух воркеров.

```powershell
docker compose stop -t 0 "backup-$($job.worker_id)"
docker compose ps -a
Start-Sleep 15
(Invoke-RestMethod $url).backup_job
Start-Sleep 12
(Invoke-RestMethod $url).backup_job
```

Ожидай другого владельца, attempts 2 и VERIFIED. При RUNNING повтори последнюю строку через несколько секунд. Сверь с `lease-history.txt`. В контрольном прогоне второй воркер получил задание через 0,023 с после истечения аренды. Условие завершения сверяет статус, владельца и номер попытки.

**Обязательно верни обычную задержку и оба воркера**, даже если пропустил момент остановки.

```powershell
$env:WORKER_DELAY_SECONDS = '0'
docker compose up -d --no-deps --force-recreate backup-worker-1 backup-worker-2
docker compose exec -T api python -m scripts.final_lab audit
```

## 6–8 мин · потеря узла и восстановление

Сравни Tablet-UUID и Leader-IP одной таблицы. Для живого показа останови yb2. Если он сейчас ведомый, смены лидера может не быть. Проверь также `ledger_entries`. В сохранённом опыте при остановке yb3 лидер transfers перешёл на yb1, а лидер ledger_entries остался на yb2. Покажи снимки 04 и 05.

```powershell
$table = 'transfers'
docker compose exec -T yb1 bin/yb-admin --master_addresses $masters list_tablets ysql.yugabyte $table 0 include_followers
docker compose stop yb2
Start-Sleep 6
docker compose exec -T yb1 bin/yb-admin --master_addresses $masters list_tablets ysql.yugabyte $table 0 include_followers
docker compose exec -T api python -m scripts.final_lab probe $w.first.from_account $w.first.to_account 1
docker compose start yb2
Start-Sleep 20
docker compose exec -T yb1 bin/yb-admin --master_addresses $masters list_all_tablet_servers
docker compose exec -T yb1 bin/yb-admin --master_addresses $masters list_tablets ysql.yugabyte $table 0 include_followers
Invoke-RestMethod "$api/health"
docker compose exec -T api python -m scripts.final_lab audit
Get-Content "$ev/probe-summary.txt"
```

Даже при ошибке запроса **верни yb2**. Дождись трёх ALIVE, пустого `invalid_ledger` и нулевых `unfinished`, `no_receipt`. У каждого tablet свой лидер. При RF3 двух голосов хватает для записи. В отдельной контрольной попытке с таймаутом 30 с запрос прошёл за 13,691 с при выключенном yb2. Короткий запрос может дать ReadTimeout. Не повторяй платёж с новым ключом вслепую.

Опыт с двумя узлами уже записан. Покажи `Get-Content "$ev/two-probe.jsonl"` и `Get-Content "$ev/two-committed.txt"`. Оба запроса превысили таймаут. После восстановления оба ключа нашлись. Из этого нельзя заключить, что запись прошла без большинства.

## 8–10 мин · сохранность после redeploy

Дождись полной готовности кластера. Сверь платёж и содержимое резервной копии до и после пересоздания контейнеров. Не добавляй `-v` к `down` — этот флаг удаляет тома.

```powershell
$backup = "$api/files/$fid/download/backup"
$old = Join-Path $env:TEMP "$fid-before.json"
Invoke-WebRequest $backup -OutFile $old
$before = (Invoke-RestMethod "$api/transfers/$tid").receipt.sha256
docker compose --profile cluster down
docker compose --profile cluster up -d
docker compose ps
Invoke-RestMethod "$api/health"
```

Дождись `ok`. Compose ждёт готовности YSQL на yb1, а воркеры ждут здорового API. Пока кластер запускается, покажи результаты нагрузки, объясни ограничение одного физического хоста и распределение работы из WORKLOG.md.

```powershell
$after = Invoke-RestMethod "$api/transfers/$tid"
$after.transfer_id -eq $tid
$after.receipt.sha256 -eq $before
$new = Join-Path $env:TEMP "$fid-after.json"
Invoke-WebRequest $backup -OutFile $new
(Get-FileHash $old).Hash -eq (Get-FileHash $new).Hash
docker compose exec -T api python -m scripts.final_lab audit
Get-Content "$ev/load.csv"
```

Ожидай три True и отсутствие ошибок сверки. Время HTTP в load.csv не включает ожидание бэкапа. После демонстрации открой слайды.

## Перед viva и после защиты

- Повтори [вопросы и маленькие изменения](FINAL_GUIDE_RU.md#вопросы-viva-и-маленькие-изменения). Для изменения кода используй рабочую копию в корне. Сохрани тег и измеренный релиз неизменными.
- Для тренировки найди AccountIn в app/main.py и test_initial_balance_precision в tests/test_integration.py. Объясни, почему 1.005 даёт 422, а 1.01 сохраняется точно. В отдельной копии добавь случай 0.01, проверь ответ создания и чтения. Пересобери API и запусти `docker compose exec -T api pytest -q tests/test_integration.py::test_initial_balance_precision`. Запиши в WORKLOG только реально сделанную правку и её результат.
- Покажи [журнал вклада](WORKLOG.md). Расскажи, какую часть дал Endterm, как применялся ИИ и что ты можешь объяснить и изменить самостоятельно.
- После защиты останови стек командой `docker compose --profile cluster stop`. Четыре тома сохранятся.
