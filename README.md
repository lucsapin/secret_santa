# Welcome to the Secret Santa project

Repository layout:

```text
secret_santa/
├── config/
│   ├── specific/
│   ├── couples_and_singles.yaml
│   └── couples_only.yaml
├── src/
│   └── secret_santa.py
├── tests/
├── CHANGELOG.md
├── README.md
├── CHANGELOG.md
└── requirements.txt
```


## Usage

```bash
python3 path/to/secret_santa.py [--dry-run] <config_file>
```

- add `--dry-run` for a test run that will display the results in stdout
- a configuration file is required to get the list of participants and the potential rules. It must follow the following pattern:

    ```yaml
    event_name: "Secret Santa 2025"

    participants:
    - name: "Alice"
      email: "alice@example.com" # no email sent if ""
      group: "groupe_name"
    - name: "Bob"
      email: "bob@example.com"
      group: ""
    # Add more participants as needed

    rules:
      forbidden_pairs: []
      disallow_same_group: false|true
    ```

- two rules are implemented currently:
  - you can list some forbidden pairs, eg ["Alice", "Bob"] means that Alice can't offer to Bob.
  - you can add participants to groups, and enable the option `disallow_same_group` so that person from the same group won't get sorted together
- use a .env file to configure your smtp mail, for example:
  - EMAIL_HOST="smtp.gmail.com" # if you have a google mail address
  - EMAIL_PORT=""
  - EMAIL_USER="your@email.address"
  - EMAIL_PASSWORD="your password"
  Ask your favorite AI agent or web browser to get information on this.
- add your specific config files in config/specific so that it's not shared in the remote repo.