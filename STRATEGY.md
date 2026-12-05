# Strategi: Anak Anjing Mengintip dari Keranjang

## Konsep

Seekor anak anjing mungil berwarna krem keemasan sedang mengintip dari
dalam sebuah keranjang anyaman hangat. Hanya kepala dan dua cakar
depannya yang terlihat di atas bibir keranjang, seolah ia baru saja
bangun dan penasaran melihat siapa yang datang. Kepalanya sedikit
miring, tatapannya lurus ke arah penonton, seolah meminta diangkat dan
dipeluk. Gambar ini dirancang untuk menang di kesan pertama: orang
harus spontan berkata "aww" dalam satu detik pertama melihatnya.

## Wajah sebagai pusat

Wajah adalah segalanya. Matanya sangat besar dan bulat, cokelat gelap
hampir hitam, dengan dua kilau putih di setiap mata, satu besar dan
satu kecil, sehingga matanya tampak basah, hidup, dan memohon. Mata
diletakkan agak tinggi dan berdekatan, dengan jarak antar mata yang
sempit, karena itu memperkuat kesan bayi. Di atas mata ada alis kecil
yang terangkat lembut, memberi ekspresi polos dan sedikit terkejut.
Hidungnya kecil, berbentuk segitiga membulat, berwarna merah muda
kecokelatan, dengan satu kilau kecil di ujungnya. Di bawah hidung ada
mulut mungil melengkung ke atas seperti senyum malu, dengan ujung
lidah merah muda yang sangat kecil mengintip di tengah. Pipi sedikit
merona dengan warna merah muda yang sangat samar.

## Telinga, pita, dan cakar

Telinganya panjang dan terkulai ke bawah, berwarna madu keemasan yang
sedikit lebih gelap dari bulu wajah, membingkai wajah dari kedua sisi
seperti tirai lembut, dan menjulur cukup jauh ke luar kepala supaya
langsung terbaca sebagai telinga anak anjing. Telinga kiri memakai
pita kecil berwarna mawar berdebu yang diikat rapi, satu-satunya
aksesori, dan pitanya kecil supaya tidak mencuri perhatian dari wajah.
Dua cakar depannya bertumpu di atas bibir keranjang, jari-jarinya
menghadap penonton. Setiap cakar diberi tiga bantalan jari kecil
berbentuk oval berwarna merah muda pucat di ujungnya, detail kecil
yang membuat orang gemas. Bulu di dada yang terlihat di antara kedua
cakar berwarna krem pucat dengan gradasi lembut.

## Keranjang dan latar

Keranjangnya berwarna cokelat tan hangat, dengan anyaman horizontal
yang terlihat jelas tapi tidak kasar: pita-pita anyaman bergantian
terang dan gelap, plus bayangan lembut di bagian dalam keranjang di
belakang kepala anak anjing supaya kepala terasa berada di dalam,
bukan menempel di depan. Bibir keranjang sedikit lebih tebal dan lebih
gelap, memberi garis batas yang rapi antara anak anjing dan keranjang.
Latar belakang lembut dan sederhana supaya tidak bersaing dengan
wajah: gradasi vertikal dari warna persik pucat di atas ke krem hangat
di bawah, dengan beberapa lingkaran besar yang sangat buram dalam warna
merah muda pastel dan hijau sage di sudut-sudut, seperti cahaya yang
kabur. Beberapa kelopak bunga kecil melayang pelan di dekat tepi
gambar, tidak lebih dari lima, dan semuanya sangat pudar. Cahaya
datang dari kiri atas, memberi kilau hangat di sisi kiri kepala dan
bayangan lembut di sisi kanan. Tepi gambar diberi gelap samar yang
sangat halus di sudut-sudut, supaya mata penonton tertuju ke tengah.

## Komposisi dan palet

Kepala anak anjing mengisi sekitar enam puluh persen lebar gambar dan
diletakkan sedikit di atas tengah, keranjang mengisi sepertiga bawah,
dan ada ruang napas kosong di atas kepala. Wajah harus terbaca jelas
bahkan saat gambar dilihat kecil, karena juri membandingkan gambar
berpasangan dengan cepat. Palet keseluruhan hangat dan lembut: krem,
madu keemasan, persik pucat, mawar berdebu, cokelat tan, dengan aksen
hijau sage yang sangat sedikit. Tidak ada warna mencolok, tidak ada
hitam pekat kecuali pupil mata, tidak ada teks, tidak ada watermark.

## Cara menggambar

Program ditulis dalam Python murni, hanya memakai pustaka standar,
tanpa pustaka gambar eksternal, tanpa jaringan, tanpa membaca file
apa pun dari luar. Gambar dibuat pada kanvas dua kali lebih besar dari
ukuran akhir, lalu setiap kelompok empat piksel dirata-rata menjadi
satu piksel, sehingga semua tepi tampak halus. Setiap bentuk diberi
bayangan lembut dan sorotan terang di sisi yang menghadap cahaya.
Mata digambar berlapis: lingkaran gelap besar, lalu lingkaran iris,
lalu pupil hitam, lalu dua kilau putih kecil. Ukuran akhir gambar
sembilan ratus kali sembilan ratus piksel, dan program sepenuhnya
deterministik: setiap kali dijalankan menghasilkan byte yang persis
sama.
