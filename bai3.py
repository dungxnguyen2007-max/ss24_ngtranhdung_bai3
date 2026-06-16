import re

# ==============================================================================
# (1) PHÂN TÍCH THIẾT KẾ (CODE REVIEW & ARCHITECTURE)
# ==============================================================================
"""
1. point_value_vnd làm Class Attribute vì đây là chính sách quy đổi chung áp dụng cho 
   toàn bộ hệ thống cửa hàng, không thuộc về riêng lẻ bất kỳ khách hàng nào. 
   Nếu khai báo trong __init__ (Instance Attribute), mỗi thẻ sẽ giữ một bản sao tỷ giá riêng. 
   Khi chạy Chức năng 5, ta sẽ phải lặp qua từng thẻ để cập nhật hoặc các thẻ mới tạo sau đó 
   sẽ bị lệch tỷ giá, gây bất đồng bộ dữ liệu và thất thoát tài chính.

2. is_valid_card_id dùng @staticmethod vì logic kiểm tra định dạng chuỗi ký tự (Regex) 
   mang tính chất bổ trợ (utility), hoàn toàn độc lập với trạng thái của một đối tượng cụ thể 
   hay dữ liệu của toàn lớp. Việc dùng @staticmethod giúp ta gọi hàm kiểm tra ngay lập tức 
   từ tên Class (MemberCard.is_valid_card_id) mà KHÔNG cần khởi tạo đối tượng trước, 
   tránh việc tạo ra các thực thể "rác" có mã sai quy định trong bộ nhớ.

3. Tính đóng gói bằng Name Mangling (__points) giúp ẩn thuộc tính và chặn đứng hành vi 
   thay đổi điểm số trực tiếp trái phép từ bên ngoài (ví dụ: card.__points = 9999). 
   Điểm số chỉ có thể biến động thông qua các cổng nghiệp vụ hợp lệ đã được kiểm tra chặt chẽ 
   là earn_points() và redeem_points(), giải quyết triệt để bài toán gian lận điểm thưởng.
"""

# ==============================================================================
# (2) TRIỂN KHAI CODE
# ==============================================================================

class MemberCard:
    # Class Attribute - Tỷ giá quy đổi điểm chung toàn hệ thống
    point_value_vnd = 1000

    def __init__(self, card_id, name):
        self.card_id = card_id
        self.name = name
        # Encapsulation bằng cơ chế Name Mangling
        self.__points = 0
        self.__tier = "Standard"

    # Getter cho thuộc tính __points (Read-only, không có setter)
    @property
    def points(self):
        return self.__points

    # Getter cho thuộc tính __tier (Read-only)
    @property
    def tier(self):
        return self.__tier

    # Static Method để kiểm tra định dạng mã thẻ (Chặn rc01, RCA1, RC100,...)
    @staticmethod
    def is_valid_card_id(card_id):
        # Định dạng bắt đầu bằng 'RC' viết hoa và theo sau bởi đúng 2 chữ số
        return bool(re.match(r"^RC\d{2}$", card_id))

    # Instance Method: Tích điểm khi khách mua hàng
    def earn_points(self, bill_amount):
        if bill_amount <= 0:
            print("Số tiền hóa đơn không hợp lệ!")
            return
        
        points_earned = int(bill_amount // 10000)
        self.__points += points_earned
        print(f"\nKhách hàng: {self.name}")
        print(f"Hóa đơn: {bill_amount:,.0f} VNĐ")
        print(f"Số điểm được tích: {points_earned}")
        print(f"Tổng điểm hiện tại: {self.__points}")
        
        # Tự động thăng hạng lên VIP nếu đạt điều kiện
        if self.__points >= 100 and self.__tier != "VIP":
            self.__tier = "VIP"
            print("\nChúc mừng! Khách hàng đã được nâng hạng lên VIP.")
            
        print(f"Hạng thẻ hiện tại: {self.__tier}")

    # Instance Method: Tiêu điểm đổi ưu đãi
    def redeem_points(self, points_to_use):
        if points_to_use <= 0:
            print("Số điểm sử dụng phải lớn hơn 0!")
            return
            
        if points_to_use > self.__points:
            print("\nKhông thể đổi điểm!")
            print("Số điểm muốn sử dụng vượt quá số điểm hiện có.")
            print(f"Điểm hiện tại của khách: {self.__points}")
            print("Điểm cũ được giữ nguyên:")
            print(f"Số điểm sau giao dịch: {self.__points}")
            return

        self.__points -= points_to_use
        discount_vnd = points_to_use * MemberCard.point_value_vnd
        
        print(f"\nĐã trừ {points_to_use} điểm.")
        print(f"Khách hàng được giảm giá {discount_vnd:,.0f} VNĐ vào hóa đơn!")
        print(f"Số điểm còn lại: {self.__points}")
        print(f"Hạng thẻ hiện tại: {self.__tier}")

    # Class Method: Cập nhật tỷ giá hệ thống
    @classmethod
    def update_point_value(cls, new_value):
        if new_value <= 0:
            print("Tỷ giá mới phải lớn hơn 0 VNĐ!")
            return
        cls.point_value_vnd = new_value
        print("\nCập nhật tỷ giá thành công!")
        print(f"Tỷ giá mới: 1 điểm = {cls.point_value_vnd:,.0f} VNĐ")


# ==============================================================================
# HỆ THỐNG QUẢN LÝ - MAIN LOOP TERMINAL
# ==============================================================================

def find_card(card_id, database):
    for card in database:
        if card.card_id == card_id:
            return card
    return None

def main():
    cards_database = []
    
    # Tạo sẵn dữ liệu mẫu như đề bài để tiện kiểm thử
    card1 = MemberCard("RC01", "Nguyen Van A")
    card1.earn_points(1500000) # 150 điểm -> VIP
    card2 = MemberCard("RC02", "Tran Thi B")
    card2.earn_points(200000)  # 20 điểm -> Standard
    cards_database.extend([card1, card2])

    while True:
        print("\n===== HỆ THỐNG THẺ THÀNH VIÊN RIKKEI COFFEE =====")
        print("1. Xem danh sách thẻ thành viên")
        print("2. Đăng ký thẻ mới")
        print("3. Khách mua hàng (Tích điểm)")
        print("4. Khách dùng điểm (Đổi ưu đãi)")
        print("5. Cập nhật tỷ giá quy đổi điểm (Hệ thống)")
        print("6. Thoát chương trình")
        print("======================================================")
        
        choice = input("Chọn chức năng (1-6): ").strip()
        
        if choice == "1":
            print("\n--- DANH SÁCH THẺ THÀNH VIÊN ---")
            if not cards_database:
                print("Hệ thống chưa có thẻ thành viên nào.")
            else:
                for idx, card in enumerate(cards_database, 1):
                    print(f"{idx}. Mã: {card.card_id} | Tên: {card.name:<15} | Điểm: {card.points:<3} | Hạng: {card.tier}")
                    
        elif choice == "2":
            print("\n--- ĐĂNG KÝ THẺ THÀNH VIÊN MỚI ---")
            card_id = input("Nhập mã thẻ: ").strip()
            
            if not MemberCard.is_valid_card_id(card_id):
                print("Mã thẻ không hợp lệ! Định dạng bắt đầu bằng 'RC' và kèm 2 chữ số (VD: RC01).")
                continue
                
            if find_card(card_id, cards_database):
                print("\nMã thẻ đã tồn tại trong hệ thống!")
                print("Vui lòng kiểm tra lại.")
                continue
                
            name = input("Nhập tên khách hàng: ").strip().title()
            new_card = MemberCard(card_id, name)
            cards_database.append(new_card)
            
            print("\nĐăng ký thẻ thành viên thành công!")
            print(f"Mã thẻ: {new_card.card_id}")
            print(f"Tên khách hàng: {new_card.name}")
            print(f"Điểm ban đầu: {new_card.points}")
            print(f"Hạng thẻ: {new_card.tier}")
            
        elif choice == "3":
            print("\n--- KHÁCH MUA HÀNG - TÍCH ĐIỂM ---")
            card_id = input("Nhập mã thẻ: ").strip()
            card = find_card(card_id, cards_database)
            
            if not card:
                print("Không tìm thấy mã thẻ này trong hệ thống!")
                continue
                
            try:
                bill_amount = float(input("Nhập tổng tiền hóa đơn: ").strip())
                card.earn_points(bill_amount)
            except ValueError:
                print("Số tiền nhập vào phải là một số!")
                
        elif choice == "4":
            print("\n--- KHÁCH DÙNG ĐIỂM - ĐỔI ƯU ĐÃI ---")
            print(f"Tỷ giá hiện tại là: 1 điểm = {MemberCard.point_value_vnd:,.0f} VNĐ")
            card_id = input("Nhập mã thẻ: ").strip()
            card = find_card(card_id, cards_database)
            
            if not card:
                print("Không tìm thấy mã thẻ này trong hệ thống!")
                continue
                
            try:
                points_to_use = int(input("Nhập số điểm muốn sử dụng: ").strip())
                card.redeem_points(points_to_use)
            except ValueError:
                print("Số điểm nhập vào phải là số nguyên!")
                
        elif choice == "5":
            print("\n--- CẬP NHẬT TỶ GIÁ QUY ĐỔI ĐIỂM ---")
            print(f"Tỷ giá hiện tại: 1 điểm = {MemberCard.point_value_vnd:,.0f} VNĐ")
            try:
                new_value = float(input("Nhập tỷ giá mới cho 1 điểm: ").strip())
                MemberCard.update_point_value(new_value)
            except ValueError:
                print("Tỷ giá nhập vào phải là một số!")
                
        elif choice == "6":
            print("\nCảm ơn bạn đã sử dụng hệ thống thẻ thành viên Rikkei Coffee!")
            break
        else:
            print("Chức năng không hợp lệ, vui lòng chọn lại từ 1 đến 6.")

if __name__ == "__main__":
    main()