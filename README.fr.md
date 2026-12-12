# 🤖 Smart Robot : navigation autonome par reconnaissance de panneaux (YOLOv11 sur Raspberry Pi 4)

🇬🇧 [English version](README.md)

Robot mobile autonome qui se déplace dans un labyrinthe, détecte les obstacles avec un capteur à ultrasons et **lit des panneaux de signalisation avec une IA embarquée** (YOLOv11s entraîné sur notre propre dataset) pour décider de sa trajectoire.

> Projet universitaire de robotique, réalisé en binôme.
> 🏆 Meilleure note de la promotion.

<p align="center">
  <img src="media/demo.gif" alt="Démo du robot dans le labyrinthe (accéléré x4)" width="260">
  <br><em>Démo dans le labyrinthe (accéléré ×4). Vidéo complète : <a href="media/demo.mp4">media/demo.mp4</a></em>
</p>

<p align="center">
  <img src="docs/photos/robot_face.jpg" alt="Robot vu de face : caméra, capteur à ultrasons sur servo" width="300">
  <img src="docs/photos/robot_cote.jpg" alt="Robot vu de côté : Raspberry Pi 4 + Adeept Robot HAT" width="400">
</p>

---

## ✨ Ce que fait le robot

1. Il **avance** en mesurant en continu la distance devant lui (ultrasons, médiane de 5 mesures).
2. À **moins de 35 cm** d'un obstacle, il s'arrête et **prend une photo** avec la caméra USB.
3. Le modèle **YOLOv11s** analyse l'image et reconnaît l'un des 4 panneaux :

| Panneau reconnu | Réaction du robot |
|---|---|
| ➡️ **Droite** | rotation de 90° à droite, puis avance |
| ⬅️ **Gauche** | rotation de 90° à gauche, puis avance |
| 🛑 **Stop** | arrêt définitif |
| ⛔ **Sens interdit** / rien | balayage gauche/droite avec le servo et choix du côté le plus dégagé (demi-tour si tout est bloqué) |

Chaque image analysée est enregistrée, annotée, dans `logs_photos/` pour garder une trace des décisions.

```mermaid
flowchart TD
    A[Avancer] --> B{Obstacle < 35 cm ?}
    B -- non --> A
    B -- oui --> C[Stop + photo]
    C --> D[Inférence YOLOv11s]
    D --> E{Panneau ?}
    E -- droite --> F[Tourner à droite 90° + avancer]
    E -- gauche --> G[Tourner à gauche 90° + avancer]
    E -- stop --> H[Arrêt définitif]
    E -- interdit / rien --> I[Scan servo gauche / droite]
    I --> J{Un côté libre ≥ 25 cm ?}
    J -- oui --> K[Tourner vers le côté le plus dégagé + avancer]
    J -- non --> L[Reculer + demi-tour]
    F --> A
    G --> A
    K --> A
    L --> A
```

---

## 🔧 Matériel

| Élément | Détail |
|---|---|
| Châssis | Elegoo Smart Robot Car Kit V4 (4 moteurs DC) |
| Cerveau | Raspberry Pi 4, Ubuntu 22.04 |
| Carte moteurs | Adeept Robot HAT (PCA9685 en I²C, adresse `0x5F`). Le câblage du kit a été adapté au HAT |
| Distance | Capteur à ultrasons HC-SR04 (TRIG = GPIO 23, ECHO = GPIO 24) |
| « Tête » | Servomoteur (canal PWM 0) qui oriente le capteur à ultrasons |
| Vision | Caméra USB (`/dev/video0`) |

---

## 🧠 Intelligence artificielle

- **Modèle** : YOLOv11**s** (Ultralytics), un bon compromis entre précision et vitesse pour une carte limitée comme le Raspberry Pi 4.
- **Dataset maison** : les 4 panneaux ont été imprimés puis photographiés sous de nombreux angles, avec différents fonds et éclairages.
- **Annotation** : boîtes englobantes tracées à la main dans **Label Studio**, export au format YOLO.
- **Entraînement** : sur Google Colab (GPU), voir [`training/`](training/).
- **Déploiement** : le modèle entraîné (`my_model.pt`) tourne directement sur le Raspberry Pi avec Ultralytics.

---

## 🎛️ Calibration

Le robot n'a pas d'encodeurs : les rotations et déplacements sont gérés par vitesse et durée. Les paramètres ont été ajustés par essais successifs en conditions réelles :

| Paramètre | Valeur | Pourquoi |
|---|---|---|
| `DISTANCE_STOP` | 35 cm | assez tôt pour éviter la collision et laisser le temps à l'analyse caméra, sans arrêts inutiles |
| `ANGLE_CENTER` | 105° | le servo n'est pas exactement centré à 90° à cause du montage mécanique |
| `DISTANCE_FREE_SIDE` | 25 cm | espace minimal pour considérer un côté comme libre |
| `SPEED_FWD` / `SPEED_TURN` | 0.35 / 0.45 | avance stable et rotation nette sur place |
| `TIME_TURN` | 0.5 s | correspond à environ 90° |
| `TIME_ESCAPE` | 1.2 s | avance « à l'aveugle » après un virage pour ne pas redétecter le même mur |
| `CONF_THRESHOLD` | 0.50 | seuil de confiance général de YOLO |
| `CONF_THRESHOLD_STOP` | 0.63 | plus strict pour le **stop**, car une fausse détection arrête le robot définitivement |

La caméra étant montée à l'envers, l'image est retournée (`cv2.flip(frame, -1)`) avant l'inférence.

---

## 📁 Structure du dépôt

```
├── src/
│   ├── aller.py                     # programme final (ultrasons + servo + YOLO)
│   └── etapes/                      # étapes de développement
│       ├── 01_test_moteurs.py         # test des 4 moteurs (avance / recule)
│       ├── 02_arret_obstacle_15cm.py  # avance et s'arrête à 15 cm d'un obstacle
│       └── 03_scan_servo_photo.py     # évitement par scan servo + photo
├── training/                        # notebook d'entraînement YOLO (Colab)
├── model/                           # poids du modèle entraîné (my_model.pt)
├── docs/                            # rapport (FR + EN) et photos
├── media/                           # vidéo et GIF de démo
└── requirements.txt
```

---

## 🚀 Lancer le projet sur le Raspberry Pi

```bash
git clone https://github.com/mrus-lw/smart-robot-yolo.git
cd smart-robot-yolo

python3 -m venv --system-site-packages venv
source venv/bin/activate
pip install -r requirements.txt

# Vérifier que la caméra est reconnue
ls /dev/video*

# Placer le modèle dans model/my_model.pt, puis :
python3 src/aller.py
```

`Ctrl+C` arrête les moteurs et libère la caméra proprement. Pour utiliser un autre modèle : `MODEL_PATH=/chemin/vers/modele.pt python3 src/aller.py`.

---

## 🛣️ Limites et pistes d'amélioration

- **Pas d'encodeurs** : les virages dépendent de la batterie et du sol. Des encodeurs ou une IMU rendraient les rotations plus précises.
- **ROS 2 Humble et Gazebo** ont été installés et testés au début du projet (sur le Pi et en VM), mais le programme final est un script Python autonome. Prochaine étape logique : découper le code en nœuds ROS 2 (capteur, vision, décision, moteurs) et simuler le robot dans Gazebo.
- **Vitesse d'inférence** : exporter le modèle en NCNN ou ONNX accélérerait la détection sur le Pi.

---

## 👥 Auteurs

Réalisé par [mrus-lw](https://github.com/mrus-lw) et son binôme.
