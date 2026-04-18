from setuptools import setup

setup(
    name='script-meteo',
    version='1.0.0',
    py_modules=['meteo'],
    install_requires=[
        'requests',
        'python-dotenv'
    ],
    entry_points={
        'console_scripts': [
            'meteo=meteo:main',
        ],
    },
    author='Serges',
    description='Affiche la météo en ligne de commande',
)
