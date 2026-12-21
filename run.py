import sys
import subprocess


def run_pipeline(model_name):
    stages = [
        'prepare',
        'evaluate',
        'validate',
        'publish'
    ]

    for stage in stages:
        print(f'\n=== {stage.upper()} ===', flush=True)

        result = subprocess.run([
            sys.executable,
            '-m',
            f'pipeline.{stage}',
            model_name
        ])

        if result.returncode != 0:
            print(f'\nPIPELINE STOPPED AT {stage.upper()}')
            sys.exit(result.returncode)

    print('\nPIPELINE COMPLETED')


if __name__ == '__main__':
    run_pipeline(sys.argv[1])
