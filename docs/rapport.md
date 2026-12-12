Projet Smart Robot

🇬🇧 [English version](report.md)

**Premier partie : Raspberry pi 4 (configuration)**

**Introduction :**  
Cette partie a pour objectif de configurer et tester un kit Raspberry Pi 4\. L’objectif principal était d’installer l’interface graphique, de mettre en place le système ROS (Robot Operating System).

1. **Installation de l’interface graphique :**  

Après avoir installé Ubuntu 22.04 sur la carte Raspberry Pi 4, il a été nécessaire d’ajouter une interface graphique complète pour faciliter l’interaction avec le système. Les commandes suivantes ont été exécutées pour installer le bureau GNOME minimal :

**Commandes :**   
sudo apt update   
sudo apt upgrade \-y   
sudo apt install ubuntu-desktop \-y   
sudo reboot

Une fois le redémarrage effectué, le bureau Ubuntu était pleinement fonctionnel, offrant un environnement graphique fluide sur le Raspberry Pi.

2. **Installation et configuration de ROS :**   

L’installation de ROS (Robot Operating System) a été réalisée pour permettre le développement et la gestion de nœuds robotiques. Les étapes principales ont été les suivantes :

**Etapes :**   
1\. Ajout des sources ROS :   
sudo sh \-c 'echo "deb http\://packages.ros.org/ros2/ubuntu \$(lsb\_release \-sc) main" \> /etc/apt/sources.list.d/ros-latest.list' 

2\. Installation des clés :   
sudo apt install curl \-y curl \-s https\://raw.githubusercontent.com/ros/rosdistro/master/ros.asc \| sudo apt-key add \-

3\. Installation de ROS Humble :   
sudo apt update sudo apt install ros-humble-desktop \-y

4\. Configuration de l’environnement :   
echo 'source /opt/ros/humble/setup.bash' \>\> \~/.bashrc source \~/.bashrc

Une fois ces étapes terminées, ROS était pleinement opérationnel sur le Raspberry Pi, prêt à exécuter des nœuds et packages de test. 

3. **Test avec jeu interactif**   

Pour valider le bon fonctionnement du kit Raspberry Pi et de ROS, un petit jeu interactif a été exécuté. Ce jeu utilisait les entrées clavier pour déplacer un élément à l’écran, montrant la fluidité de la carte et la réactivité de l’interface graphique. 

Les tests ont montré que le système était stable, rapide et adapté à des applications robotiques simples. Cette configuration servira de base pour des projets plus avancés, incluant la détection d’objets, la navigation ou le traitement d’images.

**Conclusion :**   
Le projet Raspberry Pi 4 a permis de mettre en place un environnement complet incluant une interface graphique et le système ROS. Les essais pratiques ont démontré la fiabilité du matériel et du système d’exploitation, ouvrant la voie à de futurs développements robotiques.

**Deuxième partie : Montage du Smart Robot Car Kit V4 (with camera) de chez Elegoo**  
Pour ce projet, nous avons assemblé un robot Elegoo en suivant le tutoriel vidéo fourni par le fabricant sur son [https\://www\.elegoo.com/blogs/arduino-projects/elegoo-smart-robot-car-kit-v4-0-tutorial](https://www.elegoo.com/blogs/arduino-projects/elegoo-smart-robot-car-kit-v4-0-tutorial)

**Troisième partie : création d’une machine virtuel pour entrainement sur gazebo** 

Nous avons créé une machine virtuelle sous VMware, basée sur Ubuntu 22.04 LTS et configurée avec 32 Go de mémoire. Une fois la machine opérationnelle, nous avons procédé à l'installation de Gazebo à l'aide des commandes listées ci-après :

sudo apt update  
sudo apt upgrade \-y  
sudo apt install gazebo  
sudo apt install gazebo-common gazebo-tools gazebo-plugin-base

une fois l’installation terminée ils nous a fallu juste lancer gazebo via la commande :   
gazebo

**quatrième partie : premier code sur le robot**

Cette section est dédiée à la création d'un code initial. Nous commencerons par explorer le fonctionnement des quatre moteurs du robot, puis nous enrichirons ce code en y intégrant l'utilisation du capteur de distance. 

Pour le raccordement de nos moteurs et capteurs, nous avons opté pour l'utilisation d'une carte Adeept Robot HAT, conçue spécifiquement pour le Raspberry Pi 4\. Cette carte se superpose au Raspberry Pi et facilite grandement la connexion des différents composants moteurs du robot. Néanmoins, quelques ajustements et modifications des câbles ont été nécessaires pour adapter les connexions des composants au HAT.

Une fois les branchements réalisés, nous avons commencé par écrire un code de test. Ce code permettait au robot d'avancer puis de reculer sans interruption, afin de vérifier le bon fonctionnement des moteurs.

lien du code : [01\_test\_moteurs.py](../src/etapes/01_test_moteurs.py)

Nous avons ensuite enrichi ce code en intégrant l'utilisation du capteur de distance. L'objectif est simple : le robot doit avancer jusqu'à détecter un obstacle situé à 15 cm de lui, puis s'arrêter immédiatement.

lien du code : [02\_arret\_obstacle\_15cm.py](../src/etapes/02_arret_obstacle_15cm.py)

L'analyse du code initial a permis de rapidement comprendre le fonctionnement du capteur de distance à ultrasons, fondation de l'intégration de la prise de décision au robot mobile.

Le capteur, fixé sur un servomoteur, devient un "œil" mobile simulant une perception spatiale.

Le processus de décision est le suivant :

1. **Détection et Arrêt d'Urgence :** Si le capteur détecte un obstacle à moins de 20 cm en mode croisière, le robot s'arrête immédiatement.  
2. **Balayage de l'Environnement :** Le servomoteur balaye l'environnement pour enregistrer la 'Distance Gauche' et la 'Distance Droite'.  
3. **Analyse et Choix de Trajectoire :** Le programme compare ces deux distances pour identifier la plus grande zone libre.  
4. **Exécution de la Manœuvre :** Le robot pivote vers la direction offrant le plus d'espace (droite ou gauche).

Après la rotation, les moteurs sont réactivés pour que le robot avance dans la nouvelle direction dégagée. Cette boucle confère au robot une navigation autonome basique par évitement d'obstacles.


Ensuite, nous avons ajouté une petite caméra USB connectée au Raspberry Pi 4\. Nous avons amélioré le code de manière à ce que, lorsqu'un objet est détecté à 20 cm par le capteur, le robot s'arrête et prenne une photo avec la caméra. Cela nous permettra, une fois notre IA de reconnaissance de panneaux développée, de l'intégrer au code pour lire les panneaux rencontrés.

lien du code : [03\_scan\_servo\_photo.py](../src/etapes/03_scan_servo_photo.py)

**Partie 5 : Développement de l'intelligence artificielle pour la reconnaissance des panneaux de signalisation.**

Cette section est dédiée à la présentation détaillée de notre méthode d'entraînement et de test de notre modèle d'intelligence artificielle pour la reconnaissance des panneaux de signalisation routière.

1. Choix du modèle : 

Notre modèle de détection d'objets s'appuie sur une version préexistante, spécifiquement **YOLOv11s** (la variante *small*).

Le choix de cette variante "s" de YOLOv11 est stratégique, car elle offre un **compromis idéal entre précision et efficacité de calcul**. Cet équilibre est essentiel pour l'implémentation sur des dispositifs aux ressources limitées, comme le Raspberry Pi 4\.

Malgré ses performances pour un ordinateur monocarte, le Raspberry Pi 4 présente des contraintes de ressources. L'approche *You Only Look Once* (YOLO) est réputée pour être la **méthode la plus rapide pour la détection d'objets**, ce qui en fait un choix pertinent pour notre projet.

2. dataset : 

Pour débuter notre entraînement, la constitution d'un dataset d'images de panneaux de signalisation était essentielle. L'entraînement d'un modèle de type YOLO nécessite généralement entre 200 et 500 images.  
   
Nous avons imprimé les quatre panneaux requis (droite, gauche, sens interdit, stop) et avons procédé à une séance photo intensive. Nous avons pris des clichés sous divers angles, avec différents arrière-plans et placements, afin d'exposer notre modèle à toutes les variations possibles dans différents environnements.

3. Etiquetage des images avec Label Studio : 

Après avoir téléchargé les images, il est nécessaire de les détourer. Pour cette tâche, nous avons utilisé Label Studio.

Nous allons donc commencer par installer Anaconda, une distribution logicielle essentielle pour l'IA et la Data Science, qui nous fournira l'outil Conda pour créer et gérer un environnement virtuel stable. Cet environnement isolé garantira que Label Studio fonctionne sans conflit de dépendances.

➡️ [https\://www\.anaconda.com/download](https://www.anaconda.com/download)

Une fois l'installation terminée, ouvrez l'**Invite Anaconda (Anaconda Prompt)** afin de créer un environnement virtuel.

1. **Création de l'environnement virtuel :**  
   `conda create --name yolo-env1 python=3.12`  
2. **Activation de l'environnement :**  
   `conda activate yolo-env1`

Si l'activation est réussie, `(yolo-env1)` apparaîtra au début de la ligne de commande.

Nous pouvons maintenant procéder à l'installation de **Label Studio**.

1. **Installation de Label Studio :**  
   `pip install label-studio`  
2. **Démarrage de Label Studio :**  
   `label-studio start`

Quelques instants après l'exécution de cette commande, une page s'ouvrira dans votre navigateur. Label Studio fonctionne localement sur votre PC et l'interaction se fera via cette fenêtre.

**Configuration de Label Studio :**

1. **Créer un compte** (les détails importent peu, car tout reste en local).  
2. Sur la page des projets, **créer un nouveau projet**.  
3. **Importer les images de panneaux** téléchargées précédemment.  
4. Cliquer sur **"Labeling Setup"**.  
5. Choisir **"Object Detection with Bounding Boxes"**.  
6. Entrer les 4 types de panneaux comme libellé (*label*).  
7. **Sauvegarder** les modifications.

Il est ensuite nécessaire de délimiter manuellement chaque panneau de signalisation sur chaque image, en les encadrant au plus près de leur forme réelle, et d'y associer le libellé correct.

Après avoir annoté toutes les images, vous devez les exporter au format **YOLO with images**. Cette opération génère un fichier ZIP qui contient deux sous-dossiers :

* **Images** : regroupant les images  
* **Labels** : regroupant les étiquettes correspondantes

Il est impératif de renommer ce fichier en **data.zip** et de le placer dans votre dossier de travail, aux côtés de vos autres fichiers.

Nous pouvons enfin passer à la phase d'entraînement de notre modèle. Pour cela, nous avons créé un fichier Google Colab. Il vous suffit de suivre les instructions pour que votre modèle soit prêt à être déployé.

[entrainement.ipynb](../training/)

 **Partie 6 : Déploiement de YOLO sur Raspberry Pi et intégration dans le script aller.py**

### **6.1 Objectif de cette étape**

Après l’entraînement du modèle de détection de panneaux (fichier best.pt), l’objectif est de déployer le modèle sur le Raspberry Pi 4 et de l’utiliser en temps réel via une caméra USB. Pour cela, nous avons suivi une vidéo tutorielle expliquant l’installation de Ultralytics (YOLO) sur Raspberry Pi, puis nous avons intégré ce modèle dans notre programme principal aller.py afin de relier la vision (IA) au comportement du robot.

### **6.2 Installation d’Ultralytics sur Raspberry Pi**

Les commandes suivantes permettent de préparer l’environnement logiciel sur le Raspberry Pi.

#### **1\) Mise à jour du système**

sudo apt update && sudo apt upgrade \-y

Cette étape évite les conflits de dépendances et garantit que les paquets système sont à jour.

#### **2\) Création d’un dossier de travail**

mkdir yolo

cd yolo

Un répertoire dédié est créé pour isoler le projet.  
**Chemin de travail typique :**

* si on est dans le répertoire personnel : \~/yolo

* donc le **path complet** est souvent : /home/pi/yolo

#### **3\) Création d’un environnement virtuel Python**

python3 \-m venv \--system-site-packages venv

source venv/bin/activate

L’environnement virtuel permet d’installer Ultralytics sans modifier directement le Python système.  
Le paramètre \--system-site-packages autorise l’accès à certaines bibliothèques déjà présentes sur le Raspberry.

#### **4\) Installation des bibliothèques nécessaires**

pip install ultralytics

* ultralytics : exécute YOLO facilement (chargement du modèle, inférence, export).

### **6.3 Vérification de la caméra USB**

Avant de lancer la détection, il faut confirmer que la caméra est reconnue par Linux :

ls /dev/video\*

Si la caméra est détectée, on obtient typiquement /dev/video0.  
 Cela correspond ensuite à l’utilisation dans Python :

cap \= cv2.VideoCapture(0)

### **6.4 Téléchargement et test d’un modèle YOLOv11 (pré-entraîné)**

Le tutoriel propose d’utiliser un modèle léger **YOLOv11n** pour valider l’installation.

yolo detect predict model=yolo11n.pt

Cette commande :

* télécharge automatiquement le fichier de poids yolo11n.pt,

* lance un test de détection,

* et confirme que YOLO fonctionne correctement sur le Raspberry Pi.

 Après exécution, le fichier apparaît dans le dossier de travail :  
 \~/yolo/yolo11n.pt

### **6.5 Intégration dans notre projet : lien entre YOLO et le robot (aller.py)**

Après validation du fonctionnement de YOLO sur Raspberry Pi, nous avons remplacé le modèle de test (yolo11n.pt) par **notre modèle entraîné** sur les panneaux, nommé :

MODEL\_PATH \= "/home/pi/Desktop/projet\_robo/model/my\_model.pt”

model \= YOLO(MODEL\_PATH)

### **6.6 Comment aller.py relie la vision (YOLO) à la décision**

Dans notre programme aller.py, la boucle principale combine :

1. **Capteur ultrason**  
    Le robot avance, et lit la distance en continu :

dist\_front \= get\_distance\_cm()

Si un obstacle est détecté à moins de DISTANCE\_STOP \= 35 cm, le robot s’arrête et lance l’analyse caméra.

2. **Analyse caméra \+ IA (YOLO)**  
    La fonction detect\_sign() :

* capture une image via la caméra USB (cv2.VideoCapture(0)),

* exécute YOLO sur l’image :

results \= model(frame, conf=CONF\_THRESHOLD, verbose=False)

* récupère la classe détectée (droite, gauche, interdit, stop) via CLASS\_MAPPING,

* sauvegarde une image annotée dans logs\_photos/ (preuve de test / journalisation).

3. **Action du robot selon le panneau reconnu**  
    Selon la variable sign, le robot applique une règle :

* droite → rotation \+ avance

* gauche → rotation \+ avance

* stop → arrêt définitif

* interdit ou rien détecté → scan servo gauche/droite et choix du meilleur côté (scan\_and\_choose())

Ainsi, le panneau détecté devient une **consigne de navigation**.

### **6.7 Conclusion de la partie**

Cette étape nous a permis de passer d’un modèle entraîné “sur ordinateur” à un modèle réellement exploité sur une plateforme embarquée. Ultralytics a servi de base pour installer YOLO sur Raspberry Pi et valider la caméra. Ensuite, nous avons intégré notre modèle my\_model.pt dans le script aller.py, permettant au robot de prendre des décisions (tourner, s’arrêter, éviter) en fonction de la reconnaissance de panneaux. Cette intégration relie directement perception (vision) et action (moteurs), ce qui constitue un élément central d’un robot autonome . 

# **Partie 7 : Phase de tests, réglages et calibration du robot**

### **7.1 Objectif de la phase de tests**

Une fois l’ensemble du système intégré (moteurs, capteur ultrason, servomoteur, caméra et intelligence artificielle), une phase de tests approfondie a été menée afin d’ajuster le comportement global du robot.  
 L’objectif principal de cette étape était de **calibrer les paramètres critiques** du système pour garantir un fonctionnement fiable, cohérent et sécurisé en conditions réelles.

Cette phase s’est déroulée de manière itérative, par essais successifs, en observant directement le comportement du robot après chaque modification de paramètre.

### **7.2 Réglage du capteur ultrason (distance de sécurité)**

Le capteur ultrason joue un rôle central dans la sécurité du robot, car il permet de mesurer la distance entre le robot et un obstacle en calculant le temps de retour de l’onde sonore émise.

Dans le code, le seuil principal est défini par :

DISTANCE\_STOP \= 35

#### **Justification :**

* Une distance trop faible entraînait des arrêts tardifs et augmentait le risque de collision.

* Une distance trop élevée provoquait des arrêts trop fréquents, nuisant à la fluidité du déplacement.

Après plusieurs tests, une valeur de **35 cm** a été retenue comme compromis optimal entre sécurité, temps d’analyse caméra et continuité du mouvement.

### **7.3 Calibration du servomoteur du capteur ultrason**

Le capteur ultrason est monté sur un servomoteur afin de balayer l’environnement à gauche et à droite.

Les angles utilisés sont :

ANGLE\_RIGHT \= 0

ANGLE\_LEFT \= 180

ANGLE\_CENTER \= 105

Bien que l’angle théorique central soit de 90°, les contraintes mécaniques liées au montage du servomoteur ont nécessité un ajustement.  
 Après calibration, l’angle **105°** a été identifié comme la position correspondant réellement à une orientation frontale du capteur.

Ce réglage est essentiel pour garantir des mesures fiables lors de la détection frontale des obstacles.

### **7.4 Réglage des distances latérales pour le choix de trajectoire**

Lors des phases de scan gauche/droite, le robot compare les distances mesurées afin de choisir la direction la plus dégagée.

DISTANCE\_FREE\_SIDE \= 25

Cette valeur garantit que la direction choisie dispose d’un espace suffisant pour permettre une rotation et une avancée sans collision immédiate.

### **7.5 Ajustement des vitesses et des temps de mouvement**

Le robot ne disposant pas d’encodeurs de position, les déplacements sont contrôlés à l’aide de vitesses et de durées prédéfinies.

Principaux paramètres :

SPEED\_FWD \= 0.35

SPEED\_TURN \= 0.45

TIME\_TURN \= 0.5

TIME\_ESCAPE \= 1.2

* SPEED\_FWD assure une avance stable.

* SPEED\_TURN permet des rotations nettes sur place.

* TIME\_TURN correspond approximativement à une rotation de 90°.

* TIME\_ESCAPE permet au robot de s’éloigner d’un obstacle sans analyser immédiatement le capteur, évitant ainsi les blocages.

Ces paramètres ont été ajustés progressivement afin d’obtenir un comportement reproductible.

### **7.6 Réglage des seuils de confiance du modèle YOLO**

Pour limiter les fausses détections, des seuils de confiance ont été définis :

CONF\_THRESHOLD \= 0.50

CONF\_THRESHOLD\_STOP \= 0.63

Le panneau **STOP** nécessite un seuil plus élevé afin d’éviter un arrêt définitif non justifié, tandis que les autres panneaux sont détectés avec un seuil plus souple.

### **7.7 Conclusion de la phase de tests**

Cette phase de tests et de calibration a permis de transformer un robot fonctionnel en un robot réellement exploitable.  
 Les ajustements progressifs ont tenu compte des contraintes mécaniques, des limites des capteurs et des conditions réelles d’utilisation.  
 Le robot obtenu présente un comportement plus stable, plus fluide et plus fiable.

lien du code final : [aller.py](../src/aller.py)

# 

# **Conclusion générale du projet**

Ce projet Smart Robot a permis de concevoir et de mettre en œuvre un robot autonome combinant électronique, programmation embarquée, robotique mobile et intelligence artificielle. À partir de la configuration d’un Raspberry Pi 4 et de l’installation de ROS, le projet a évolué vers l’assemblage d’un robot mobile, le développement de codes de contrôle moteurs et capteurs, puis l’intégration d’une intelligence artificielle de reconnaissance visuelle.

L’utilisation d’un modèle YOLO entraîné spécifiquement pour la reconnaissance de panneaux de signalisation a permis d’introduire une véritable capacité de perception visuelle. L’intégration de ce modèle dans le script aller.py relie directement la vision artificielle aux actions du robot, grâce à la combinaison du capteur ultrason pour la mesure de distance et de la caméra pour l’interprétation de l’environnement.

La phase de tests et de calibration a mis en évidence l’importance des réglages fins des paramètres pour garantir un comportement cohérent et sécurisé. Ce projet constitue ainsi une base solide pour des développements futurs, tels que l’intégration complète avec ROS, la navigation cartographiée, ou l’amélioration des performances de l’IA en temps réel.

En conclusion, ce travail illustre concrètement la mise en œuvre d’un robot autonome intelligent, capable de percevoir son environnement, de prendre des décisions et d’agir de manière autonome.