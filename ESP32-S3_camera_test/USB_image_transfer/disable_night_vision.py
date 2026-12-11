"""Switch off the DFR1154's infrared LEDs without capturing a photo."""

if __package__:
    from .control_infrared_leds import main
else:
    from control_infrared_leds import main


if __name__ == "__main__":
    raise SystemExit(main(fixed_state="off"))
