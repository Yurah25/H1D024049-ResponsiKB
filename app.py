from flask import Flask, render_template, request
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    hasil_fuzzy = None
    pesan_fuzzy = None
    pesan_pakar = None

    if request.method == 'POST':
        if 'btn_fuzzy' in request.form:
            jarak_val = float(request.form.get('jarak', 5))
            waktu_val = float(request.form.get('waktu', 15))
            gaji_val = float(request.form.get('gaji', 1.5))

            jarak = ctrl.Antecedent(np.arange(0, 21, 1), 'jarak')
            waktu = ctrl.Antecedent(np.arange(0, 41, 1), 'waktu')
            gaji = ctrl.Antecedent(np.arange(0, 6, 1), 'gaji')
            kecocokan = ctrl.Consequent(np.arange(0, 101, 1), 'kecocokan')

            jarak.automf(3, names=['dekat', 'sedang', 'jauh'])
            waktu.automf(3, names=['sedikit', 'lumayan', 'banyak'])
            gaji.automf(3, names=['rendah', 'standar', 'tinggi'])
            kecocokan.automf(3, names=['rendah', 'sedang', 'tinggi'])

            rule1 = ctrl.Rule(jarak['dekat'] & waktu['banyak'] & gaji['tinggi'], kecocokan['tinggi'])
            rule2 = ctrl.Rule(jarak['jauh'] | waktu['sedikit'], kecocokan['rendah'])
            rule3 = ctrl.Rule(jarak['sedang'] & waktu['lumayan'] & gaji['standar'], kecocokan['sedang'])
            rule4 = ctrl.Rule(jarak['dekat'] & waktu['lumayan'] & gaji['standar'], kecocokan['tinggi'])
            rule5 = ctrl.Rule(jarak['sedang'] & waktu['banyak'] & gaji['rendah'], kecocokan['sedang'])

            kecocokan_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5])
            simulasi = ctrl.ControlSystemSimulation(kecocokan_ctrl)

            simulasi.input['jarak'] = jarak_val
            simulasi.input['waktu'] = waktu_val
            simulasi.input['gaji'] = gaji_val

            try:
                simulasi.compute()
                hasil_fuzzy = round(simulasi.output['kecocokan'], 2)
                if hasil_fuzzy >= 75:
                    pesan_fuzzy = "Sangat Direkomendasikan"
                elif hasil_fuzzy >= 40:
                    pesan_fuzzy = "Boleh Dicoba"
                else:
                    pesan_fuzzy = "Tidak Disarankan"
            except:
                hasil_fuzzy = 0
                pesan_fuzzy = "Nilai di luar batas"

        elif 'btn_pakar' in request.form:
            f1 = request.form.get('motor')
            f2 = request.form.get('sim')
            f3 = request.form.get('medsos')
            f4 = request.form.get('desain')
            f5 = request.form.get('ramah')
            f6 = request.form.get('malam')
            f7 = request.form.get('fisik')
            f8 = request.form.get('teliti')

            if f1 and f2 and f7:
                pesan_pakar = "Rule Terpenuhi: Posisi KURIR / DRIVER LOGISTIK. (Mobilitas & Fisik Kuat)"
            elif f3 and f4 and f5:
                pesan_pakar = "Rule Terpenuhi: Posisi ADMIN SOSIAL MEDIA. (Kreatif & Komunikatif)"
            elif f5 and f6 and f8:
                pesan_pakar = "Rule Terpenuhi: Posisi KASIR / WAITER CAFE. (Teliti, Ramah & Siap Shift Malam)"
            elif f7 and f6:
                pesan_pakar = "Rule Terpenuhi: Posisi STAFF GUDANG. (Fisik Kuat & Siap Lembur)"
            elif f5 and f8:
                pesan_pakar = "Rule Terpenuhi: Posisi CUSTOMER SERVICE. (Teliti & Ramah)"
            else:
                pesan_pakar = "Kesimpulan: Kualifikasi Anda belum memenuhi kriteria spesifik untuk posisi yang tersedia saat ini."

    return render_template('index.html', hasil_fuzzy=hasil_fuzzy, pesan_fuzzy=pesan_fuzzy, pesan_pakar=pesan_pakar)

if __name__ == '__main__':
    app.run(debug=True)