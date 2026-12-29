def run_demo(matrix_class, effect):
    """Manual display check. Run the effect until the user presses Ctrl+C."""
    from multiprocessing import Pipe

    receiver, sender = Pipe(duplex=False)
    options = effect.Options(brightness=100, effect=effect, timer=None)
    with receiver, sender:
        try:
            effect.run(matrix_class, options, receiver)
        except KeyboardInterrupt:
            pass
