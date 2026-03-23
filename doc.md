\## \*\*Service Overview\*\*



\*\*Name:\*\* `storage-monitor.service`

\*\*Location:\*\* `/home/apis/storage\_monitor/app.py`

\*\*Type:\*\* Python Flask web app

\*\*Purpose:\*\*



\* Displays storage usage of your Ubuntu server (root, other partitions) in a web page.

\* Sends email alerts if root partition usage exceeds 80%.

\* Runs continuously as a \*\*systemd service\*\*, so it starts automatically on boot.



\*\*Port:\*\* `5001`

\*\*User:\*\* `apis`



\*\*How it works:\*\*



1\. Flask app serves HTML page at `/` with table of storage info.

2\. Background thread checks disk usage every 5 minutes (`CHECK\_INTERVAL` = 300s).

3\. Sends email alert via Gmail if root exceeds 80% (with 1-hour cooldown).



\---



\## \*\*Common Problems \& Troubleshooting Steps\*\*



| Symptom                  | Possible Cause                             | How to Check / Fix                              |            |

| ------------------------ | ------------------------------------------ | ----------------------------------------------- | ---------- |

| Web not accessible       | Service stopped                            | `sudo systemctl status storage-monitor`         |            |

| Service failed           | Python error, missing library, or bad port | `sudo journalctl -u storage-monitor.service -b` |            |

| Port 5001 not open       | Service not running or blocked             | `sudo ss -tulnp                                 | grep 5001` |

| Email alerts not sent    | Wrong password, Gmail blocked, cooldown    | Check logs in `journalctl`                      |            |

| App crashes after reboot | Service not set to auto-restart            | Ensure `Restart=always` in service file         |            |



\---



\## \*\*Key Commands for Next Time\*\*



1\. \*\*Check service status:\*\*



```bash

sudo systemctl status storage-monitor

```



2\. \*\*Restart service if failed:\*\*



```bash

sudo systemctl restart storage-monitor

```



3\. \*\*Check logs for errors:\*\*



```bash

sudo journalctl -u storage-monitor.service -b

```



4\. \*\*Check if port is listening:\*\*



```bash

sudo ss -tulnp | grep 5001

```



5\. \*\*Check running Python processes (Flask app):\*\*



```bash

ps aux | grep app.py

```



6\. \*\*Enable service to auto-start on boot (if needed):\*\*



```bash

sudo systemctl enable storage-monitor

```



\---



\## \*\*Tips for Reliability\*\*



\* Keep a \*\*backup of `app.py`\*\* and `templates/` folder.

\* Consider using a \*\*virtual environment\*\* for Python to avoid library issues.

\* Monitor \*\*disk space\*\* periodically, especially `/var/log` or `/home` if it fills up.

\* Use \*\*systemd logs\*\* rather than just `print()` statements for robust debugging.



\---





