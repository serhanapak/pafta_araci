;;; SCA ground-truth isaretleme yardimcisi (AutoCAD / AutoLISP)
;;; Yukleme: APPLOAD -> bu dosya.  Komutlar:
;;;   GTR  : GT_BOLGE katmaninda plan cevresine dikdortgen
;;;   GTK  : GT_DIKEY katmanina kolon merkez noktalari (Enter ile bitir)
;;;   GTP  : GT_PERDE katmanina perde merkez noktalari
;;;   GTB  : GT_KIRIS katmanina kiris ekseni (iki nokta; Enter ile bitir)
;;;   GTPERDEYAP : secilen GT_DIKEY noktalarini GT_PERDE katmanina tasir
;;;                (perdeleri kolon noktasiyla isaretlediysen yeniden tiklamak gerekmez)
;;; Noktalar WCS'ye cevrilerek yazilir; mevcut cizime baska hicbir sey yapilmaz.

(defun sca:katman (ad renk)
  (if (not (tblsearch "LAYER" ad))
    (entmake (list '(0 . "LAYER") '(100 . "AcDbSymbolTableRecord")
                   '(100 . "AcDbLayerTableRecord") (cons 2 ad) '(70 . 0) (cons 62 renk))))
  ad)

(defun sca:nokta (katman mesaj / p n)
  (sca:katman katman (if (= katman "GT_PERDE") 30 3))
  (setvar "PDMODE" 34) (setvar "PDSIZE" -2)
  (setq n 0)
  (while (setq p (getpoint (strcat "\n" mesaj " (Enter = bitir): ")))
    (entmake (list '(0 . "POINT") (cons 8 katman) (cons 10 (trans p 1 0))))
    (setq n (1+ n)))
  (princ (strcat "\n" (itoa n) " nokta " katman " katmanina yazildi."))
  (princ))

(defun c:GTK () (sca:nokta "GT_DIKEY" "Kolon merkezi"))
(defun c:GTP () (sca:nokta "GT_PERDE" "Perde merkezi"))

(defun c:GTB (/ a b n)
  (sca:katman "GT_KIRIS" 6) ; mor: statik paftalarda kiris kirmizi, doseme mavi, yazi sari
  (setq n 0)
  (while (setq a (getpoint "\nKiris ekseni baslangici (Enter = bitir): "))
    (if (setq b (getpoint a "\nKiris ekseni sonu: "))
      (progn
        (entmake (list '(0 . "LINE") '(8 . "GT_KIRIS") (cons 10 (trans a 1 0)) (cons 11 (trans b 1 0))))
        (setq n (1+ n)))))
  (princ (strcat "\n" (itoa n) " kiris ekseni yazildi."))
  (princ))

(defun c:GTR (/ a b)
  (sca:katman "GT_BOLGE" 2)
  (if (and (setq a (getpoint "\nPlan bolgesi kosesi: "))
           (setq b (getcorner a "\nKarsi kose: ")))
    (progn
      (setq a (trans a 1 0) b (trans b 1 0))
      (entmake (list '(0 . "LWPOLYLINE") '(100 . "AcDbEntity") '(8 . "GT_BOLGE")
                     '(100 . "AcDbPolyline") '(90 . 4) '(70 . 1)
                     (list 10 (car a) (cadr a)) (list 10 (car b) (cadr a))
                     (list 10 (car b) (cadr b)) (list 10 (car a) (cadr b))))))
  (princ))

(defun c:GTPERDEYAP (/ ss i n e d)
  (sca:katman "GT_PERDE" 6)
  (princ "\nPerde olan GT_DIKEY noktalarini sec (tek tek ya da pencereyle), Enter: ")
  (if (setq ss (ssget '((0 . "POINT") (8 . "GT_DIKEY"))))
    (progn
      (setq i 0 n (sslength ss))
      (repeat n
        (setq e (ssname ss i) d (entget e))
        (entmod (subst '(8 . "GT_PERDE") (assoc 8 d) d))
        (setq i (1+ i)))
      (princ (strcat "\n" (itoa n) " nokta GT_PERDE katmanina tasindi.")))
    (princ "\nGT_DIKEY noktasi secilmedi."))
  (princ))

;;; GTSORU: inceleme modunda programin emin olmadigi kiris adaylarini
;;; (GT_KIRIS_SORU) tek tek gosterir. K = kiris (GT_KIRIS'e tasinir),
;;; Y = kiris degil (silinir), B = bilmiyorum (yerinde kalir).
(defun c:GTSORU (/ ss i n e d a b cx cy r k os ce)
  (setq os (getvar "OSMODE") ce (getvar "CMDECHO")) (setvar "OSMODE" 0) (setvar "CMDECHO" 0)
  (if (setq ss (ssget "_X" '((0 . "LINE") (8 . "GT_KIRIS_SORU"))))
    (progn
      (setq i 0 n (sslength ss))
      (repeat n
        (setq e (ssname ss i) d (entget e) a (cdr (assoc 10 d)) b (cdr (assoc 11 d))
              cx (/ (+ (car a) (car b)) 2.0) cy (/ (+ (cadr a) (cadr b)) 2.0)
              r (* 0.8 (max (distance a b) 1e-9)))
        (command "_.ZOOM" "_W" (list (- cx r) (- cy r)) (list (+ cx r) (+ cy r)))
        (grdraw a b 30 1)
        (initget 1 "K Y B")
        (setq k (getkword (strcat "\n" (itoa (1+ i)) "/" (itoa n) ": Turuncu cizgi kiris mi? [K evet/Y hayir, sil/B bilmiyorum]: ")))
        (cond ((= k "K") (entmod (subst '(8 . "GT_KIRIS") (assoc 8 d) d)))
              ((= k "Y") (entdel e)))
        (command "_.REDRAW")
        (setq i (1+ i)))
      (princ "\nGT_KIRIS_SORU bitti."))
    (princ "\nGT_KIRIS_SORU katmaninda cizgi yok."))
  (setvar "OSMODE" os) (setvar "CMDECHO" ce)
  (princ))

(princ "\nSCA GT: GTR (bolge), GTK (kolon), GTP (perde), GTB (kiris), GTPERDEYAP, GTSORU yuklendi.")
(princ)
