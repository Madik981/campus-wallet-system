# Campus Wallet · демонстрация за 10 минут

Это сценарий для готового стенда Мади. Открой **PowerShell 7** в корне проекта и оставь это окно открытым до конца показа. Команды выполняй по одной строке. Для развёртывания на другом ПК или повторения замеров см. [полную инструкцию](FINAL_GUIDE_RU.md).

## До защиты

Запусти Docker Desktop за несколько минут до показа. Открой [презентацию](report/slides/Kenzhebayev_Madi_Final_Slides.pptx) и [папку с доказательствами](evidence/final/CWFB-MADI-RUN02/). Снимки и логи уже сохранены. Новая демонстрация добавит в локальную БД тестовые счета и переводы, поэтому итоговые счётчики вырастут. Числа отчёта относятся к сохранённому прогону 14 декабря.

```powershell
$ev = Resolve-Path evidence/final/CWFB-MADI-RUN02
git rev-parse 'final-release^{commit}'
Set-Location .demo/release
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

Оба SHA начинаются с `2ec3ca9`. В ответе API должны быть `ok` и `CWFB-MADI-RUN02`, у всех трёх серверов статус `ALIVE`. Два адреса в `$masters` нужны для связи с кластером даже при остановленном yb2. Если API только запускается, подожди и повтори последние три команды. При проблемах смотри `docker compose logs --tail 30 api backup-worker-1 backup-worker-2`. Не выводи `.env`, `$cfg` и `$headers` на проектор.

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
$r[-2].hashes
$f = docker compose exec -T api python -m scripts.final_lab file | ConvertFrom-Json
$f[2] | Format-List http,backup_present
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

Ожидай другого владельца, attempts 2 и VERIFIED. При RUNNING повтори последнюю строку через несколько секунд. Сверь с `lease-history.txt`. В контрольном прогоне второй воркер получил задание через 0,892 с после истечения аренды. Условие завершения сверяет статус, владельца и номер попытки.

**Обязательно верни обычную задержку и оба воркера**, даже если пропустил момент остановки.

```powershell
$env:WORKER_DELAY_SECONDS = '0'
docker compose up -d --no-deps --force-recreate backup-worker-1 backup-worker-2
docker compose exec -T api python -m scripts.final_lab audit
```

## 6–8 мин · потеря узла и восстановление

Сравни одинаковый Tablet-UUID и поле Leader-IP до и после остановки. Для показа используй таблицу, у которой сейчас лидер yb2. В сохранённом опыте это была transfers. Если лидер другой, объясни, почему остановка его реплики может не поменять лидера.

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
Invoke-RestMethod "$api/health"
docker compose exec -T api python -m scripts.final_lab audit
Get-Content "$ev/probe-summary.txt"
```

Даже при ошибке запроса **верни yb2**. Дождись трёх ALIVE, пустого `invalid_ledger` и нулевых `unfinished`, `no_receipt`. У каждого tablet свой лидер. При RF3 двух голосов хватает для записи. В отдельной контрольной попытке с таймаутом 30 с запрос прошёл за 11,555 с при выключенном yb2. Короткий запрос может дать ReadTimeout. Не повторяй платёж с новым ключом вслепую.

Опыт с двумя узлами уже записан. Покажи `Get-Content "$ev/two-probe.jsonl"` и `Get-Content "$ev/two-committed.txt"`. Оба запроса превысили таймаут. После восстановления оба ключа нашлись. Из этого нельзя заключить, что запись прошла без большинства.

## 8–10 мин · сохранность после redeploy

Дождись полной готовности кластера. Сверь платёж и содержимое резервной копии до и после пересоздания контейнеров. Не добавляй `-v` к `down` — этот флаг удаляет тома.

```powershell
$backup = "$api/files/$fid/download/backup"
$old = (Invoke-WebRequest $backup).Content
$before = (Invoke-RestMethod "$api/transfers/$tid").receipt.sha256
docker compose --profile cluster down
docker compose --profile cluster up -d
docker compose ps
Invoke-RestMethod "$api/health"
```

Дождись `ok`. После холодного старта воркеры иногда перезапускаются, пока поднимается БД.

```powershell
$after = Invoke-RestMethod "$api/transfers/$tid"
$after.transfer_id -eq $tid
$after.receipt.sha256 -eq $before
$new = (Invoke-WebRequest $backup).Content
[System.Linq.Enumerable]::SequenceEqual([byte[]]$old,[byte[]]$new)
docker compose exec -T api python -m scripts.final_lab audit
Get-Content "$ev/load.csv"
```

Для проверки резервной копии нужен ответ в байтах. Если PowerShell вернул строку, вместо SequenceEqual выполни `$old -ceq $new`. Ожидай три True и отсутствие ошибок сверки. После демонстрации открой слайды. Лучший результат в серии дал уровень с пятью клиентами — 12,67 запроса/с. Время HTTP не включает ожидание бэкапа.

## Перед viva и после защиты

- Повтори [вопросы и маленькие изменения](FINAL_GUIDE_RU.md#вопросы-viva-и-маленькие-изменения). Для изменения кода используй рабочую копию в корне. Сохрани тег и измеренный релиз неизменными.
- Покажи [журнал вклада](WORKLOG.md). Расскажи, какую часть дал Endterm, как применялся ИИ и что ты можешь объяснить и изменить самостоятельно.
- После защиты останови стек командой `docker compose --profile cluster stop`. Четыре тома сохранятся.
