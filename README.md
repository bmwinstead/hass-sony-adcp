# Sony ADCP Projector for Home Assistant

This custom integration controls a Sony projector through the ADCP protocol.
It replaces YAML and scripts with a normal Home Assistant setup in the UI.

## Tested with

- Sony VPL-VW295ES.
- Power control is **not verified** on real hardware. See "Power control" below.

## Install

1. Open HACS in Home Assistant.
2. Open the menu and select **Custom repositories**.
3. Add `https://github.com/bmwinstead/hass-sony-adcp` with the type **Integration**.
4. Download **Sony ADCP Projector** and restart Home Assistant.
5. Go to **Settings**, **Devices & services**, **Add integration**.
6. Select **Sony ADCP Projector**. Enter the IP address of the projector. Keep port 53595.

You need Home Assistant 2025.1.0 or newer.
You can add each projector one time. The host is the unique ID.

## Entities

All entities belong to one device.

| Entity | Type | Notes |
| --- | --- | --- |
| Power | switch | On for `startup` and `on`. Off for standby and the cooling states. |
| Input | select | `hdmi1`, `hdmi2`. |
| Picture mode | select | `cinema_film1`, `cinema_film2`, `ref`, `tv`, `photo`, `game`, `brt_cinema`, `brt_tv`, `user`. |
| Aspect | select | `normal`, `v_stretch`, `zoom_1_85`, `zoom_2_35`, `squeeze`. |
| Light source hours | sensor | Diagnostic. Unit: hours. Unknown while the projector is in standby. |
| Error | sensor | Diagnostic. `none`, or the active error names, for example `err_power,err_fan`. |
| Problem | binary sensor | Diagnostic. On when the projector reports any error. |
| Input signal | sensor | Diagnostic. The signal format, for example `3840x2160/24p`. Unavailable unless the projector is fully on. |
| Cooling | binary sensor | On for `cooling1`, `cooling2`, `saving_cooling1` and `saving_cooling2`. |

The selects and the Input signal sensor are unavailable unless the projector is fully on.

The integration does not give an HDR sensor or a color space sensor. The Sony command list has no query for the signal HDR state or the signal color space.

## How it works

- The integration polls the projector every 30 seconds.
- Each poll opens one TCP connection to port 53595, sends seven queries, and closes the connection.
- A lock makes sure that a set command and a poll do not run at the same time.
- After a set command, the integration refreshes the data at once.
- If the projector answers a query with an `err_*` reply, the value is unknown. The other values still work.
- The integration needs no extra Python packages.
- The projector must have no ADCP password. The projector must answer `NOKEY` on connect.

## Power control

The integration sends `power "on"` and `power "off"` for the power switch.
The old setup used the SDCP protocol on port 53484 for power.
No one has tested the ADCP power command on a real projector yet.
If the switch does not work, open an issue and give the projector model and firmware.

## Development

1. Create a virtual environment and install `requirements_test.txt`.
2. Run `pytest`, `ruff check .`, and `ruff format --check .`.

The tests use a fake ADCP server in the test process. They do not need a projector.
The protocol code is in `custom_components/sony_adcp/adcp.py`. It does not import Home Assistant.

## License

MIT. See `LICENSE`.
