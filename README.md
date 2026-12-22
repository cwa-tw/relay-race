# relay-race：VegaFlow 接力範例

中央氣象署工作流程引擎 VegaFlow（VF）操作說明會用的範例程式。

一個 Flow 是一場 4x100 公尺接力，每個 Task 是一棒。四棒用同一個映像，只有跑者的名字不同；每一棒跑完，把接力棒（一個 JSON 檔）交給下一棒。每位跑者的秒數，取自 2012 倫敦奧運男子決賽牙買加隊的逐棒成績。

## 檔案

| 檔案 | 內容 |
|---|---|
| `relay-race.py` | 跑一棒的程式，只用 Python 標準函式庫 |
| `Dockerfile` | 把程式包成映像 |

## 程式的輸入與輸出

| 項目 | 說明 |
|---|---|
| `--this-runner` | 這一棒是誰，必填。要和下面的名字一字不差，否則程式會出錯 |
| `--previous-runner` | 上一棒是誰。空的表示這是第一棒 |
| 環境變數 `START_TIME` | 團隊的起跑時間。一定要設，第一棒設成空的 |
| `/file_exchange_space/baton.json` | 程式寫出的接力棒，內容是 `runner` 和 `start_time` |

四位跑者依序是：`Nesta Carter`、`Michael Frater`、`Yohan Blake`、`Usain Bolt`。

## 在自己的電腦上試跑

建置映像：

```bash
docker build -t relay-race .
```

跑第一棒，大約 10 秒：

```bash
mkdir -p out
docker run --rm --user "$(id -u)" -v "$PWD/out:/file_exchange_space" \
  -e START_TIME= relay-race --this-runner "Nesta Carter"
cat out/baton.json
```

跑第二棒，把第一棒交出來的 `runner` 和 `start_time` 填進去：

```bash
docker run --rm --user "$(id -u)" -v "$PWD/out:/file_exchange_space" \
  -e START_TIME="<baton.json 的 start_time>" relay-race \
  --this-runner "Michael Frater" --previous-runner "Nesta Carter"
```

在 VF 上，這個交棒的動作由 VF 代勞。

## 在 VF 上設定

第一棒的 K8s Workload Spec：

```yaml
metadata:
  namespace: <你的 namespace>
spec:
  template:
    spec:
      containers:
        - name: task
          image: kuanlianglai/relay-race:26.12.0
          args: ["--this-runner", "Nesta Carter", "--previous-runner", "{{ runner }}"]
          env:
            - name: START_TIME
              value: "{{ start_time }}"
          resources:
            requests: {cpu: 100m, memory: 64Mi}
            limits: {cpu: 200m, memory: 128Mi}
```

- `{{ runner }}` 和 `{{ start_time }}` 由 VF 填入上一棒交出來的值。第一棒沒有上一棒，所以是空的。
- Output Payload 填 `baton.json`，VF 才會把接力棒收回來交給下一棒。
- 第二到四棒只要換 `--this-runner` 的名字，並把前一棒設為上游。
- 叢集不能直接連 Docker Hub 時，`image` 要改成你的映像庫裡的位址。

## 授權

以 [MIT 授權](LICENSE)釋出，可以自由使用、修改和散布，只要保留版權聲明。
