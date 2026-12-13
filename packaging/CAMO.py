"""Entry point for the packaged desktop app (PyInstaller)."""
import multiprocessing

if __name__ == "__main__":
    multiprocessing.freeze_support()
    from camoface.desktop import main

    main()
